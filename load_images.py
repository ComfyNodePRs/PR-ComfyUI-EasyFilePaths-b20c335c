import os
import hashlib
import numpy as np
import torch
from PIL import Image, ImageOps
import itertools
import random

import folder_paths
from comfy.k_diffusion.utils import FolderOfImages
from comfy.utils import common_upscale, ProgressBar

# Constants
BIGMAX = (2**53-1)


# Utility Functions
def strip_path(path):
    """Strip quotes and whitespace from path"""
    path = path.strip()
    if path.startswith("\""):
        path = path[1:]
    if path.endswith("\""):
        path = path[:-1]
    return path


def calculate_file_hash(filename: str):
    """Hash a file based on its filename and modification time"""
    h = hashlib.sha256()
    h.update(filename.encode())
    h.update(str(os.path.getmtime(filename)).encode())
    return h.hexdigest()


def get_sorted_dir_files_from_directory(directory: str, skip_first_images: int = 0, 
                                       select_every_nth: int = 1, extensions=None):
    """Get sorted list of files from directory with filtering options"""
    directory = strip_path(directory)
    dir_files = os.listdir(directory)
    dir_files = sorted(dir_files)
    dir_files = [os.path.join(directory, x) for x in dir_files]
    dir_files = list(filter(lambda filepath: os.path.isfile(filepath), dir_files))
    
    # Filter by extension if needed
    if extensions is not None:
        extensions = list(extensions)
        new_dir_files = []
        for filepath in dir_files:
            ext = "." + filepath.split(".")[-1]
            if ext.lower() in extensions:
                new_dir_files.append(filepath)
        dir_files = new_dir_files
    
    # Start at skip_first_images
    dir_files = dir_files[skip_first_images:]
    dir_files = dir_files[0::select_every_nth]
    return dir_files


# Core Image Loading Functions
def is_changed_load_images(directory: str, image_load_cap: int = 0, skip_first_images: int = 0, 
                          select_every_nth: int = 1, **kwargs):
    """Check if images in directory have changed"""
    if not os.path.isdir(directory):
        return False
    
    dir_files = get_sorted_dir_files_from_directory(directory, skip_first_images, 
                                                     select_every_nth, FolderOfImages.IMG_EXTENSIONS)
    if image_load_cap != 0:
        dir_files = dir_files[:image_load_cap]

    m = hashlib.sha256()
    for filepath in dir_files:
        m.update(calculate_file_hash(filepath).encode())
    return m.digest().hex()


def validate_load_images(directory: str):
    """Validate that directory exists and contains files"""
    if not os.path.isdir(directory):
        return f"Directory '{directory}' cannot be found."
    dir_files = os.listdir(directory)
    if len(dir_files) == 0:
        return f"No files in directory '{directory}'."
    return True


def images_generator(directory: str, image_load_cap: int = 0, skip_first_images: int = 0, 
                    select_every_nth: int = 1, meta_batch=None, unique_id=None):
    """Generator function to load images from directory"""
    if not os.path.isdir(directory):
        raise FileNotFoundError(f"Directory '{directory} cannot be found.")
    
    dir_files = get_sorted_dir_files_from_directory(directory, skip_first_images, 
                                                     select_every_nth, FolderOfImages.IMG_EXTENSIONS)

    if len(dir_files) == 0:
        raise FileNotFoundError(f"No files in directory '{directory}'.")
    if image_load_cap > 0:
        dir_files = dir_files[:image_load_cap]
    
    sizes = {}
    has_alpha = False
    for image_path in dir_files:
        i = Image.open(image_path)
        # exif_transpose can only ever rotate, but rotating can swap width/height
        i = ImageOps.exif_transpose(i)
        has_alpha |= 'A' in i.getbands()
        count = sizes.get(i.size, 0)
        sizes[i.size] = count + 1
    
    size = max(sizes.items(), key=lambda x: x[1])[0]
    yield size[0], size[1], has_alpha
    
    if meta_batch is not None:
        yield min(image_load_cap, len(dir_files)) or len(dir_files)

    iformat = "RGBA" if has_alpha else "RGB"
    
    def load_image(file_path):
        i = Image.open(file_path)
        i = ImageOps.exif_transpose(i)
        i = i.convert(iformat)
        i = np.array(i, dtype=np.float32)
        # This nonsense provides a nearly 50% speedup on my system
        torch.from_numpy(i).div_(255)
        if i.shape[0] != size[1] or i.shape[1] != size[0]:
            i = torch.from_numpy(i).movedim(-1, 0).unsqueeze(0)
            i = common_upscale(i, size[0], size[1], "lanczos", "center")
            i = i.squeeze(0).movedim(0, -1).numpy()
        if has_alpha:
            i[:,:,-1] = 1 - i[:,:,-1]
        return i

    total_images = len(dir_files)
    processed_images = 0
    pbar = ProgressBar(total_images)
    images = map(load_image, dir_files)
    
    try:
        prev_image = next(images)
        while True:
            next_image = next(images)
            yield prev_image
            processed_images += 1
            pbar.update_absolute(processed_images, total_images)
            prev_image = next_image
    except StopIteration:
        pass
    
    if meta_batch is not None:
        meta_batch.inputs.pop(unique_id)
        meta_batch.has_closed_inputs = True
    
    if prev_image is not None:
        yield prev_image


def load_images(directory: str, image_load_cap: int = 0, skip_first_images: int = 0, 
               select_every_nth: int = 1, meta_batch=None, unique_id=None):
    """Load images from directory and return as tensors"""
    # Get the list of files that will be loaded
    dir_files = get_sorted_dir_files_from_directory(directory, skip_first_images, 
                                                     select_every_nth, FolderOfImages.IMG_EXTENSIONS)
    if image_load_cap > 0:
        dir_files = dir_files[:image_load_cap]
    
    if meta_batch is None or unique_id not in meta_batch.inputs:
        gen = images_generator(directory, image_load_cap, skip_first_images, 
                              select_every_nth, meta_batch, unique_id)
        (width, height, has_alpha) = next(gen)
        if meta_batch is not None:
            meta_batch.inputs[unique_id] = (gen, width, height, has_alpha)
            meta_batch.total_frames = min(meta_batch.total_frames, next(gen))
    else:
        gen, width, height, has_alpha = meta_batch.inputs[unique_id]

    if meta_batch is not None:
        gen = itertools.islice(gen, meta_batch.frames_per_batch)
    
    images = torch.from_numpy(np.fromiter(gen, np.dtype((np.float32, (height, width, 3 + has_alpha)))))
    
    if has_alpha:
        # tensors are not continuous. Rewrite will be required if this is an issue
        masks = images[:,:,:,3]
        images = images[:,:,:,:3]
    else:
        masks = torch.zeros((images.size(0), 64, 64), dtype=torch.float32, device="cpu")
    
    if len(images) == 0:
        raise FileNotFoundError(f"No images could be loaded from directory '{directory}'.")
    
    # Return the list of file paths that were loaded
    return images, masks, images.size(0), dir_files


def load_single_image(image_path: str):
    """Load a single image file and return as tensor"""
    image_path = strip_path(image_path)
    if not os.path.isfile(image_path):
        raise FileNotFoundError(f"Image '{image_path}' cannot be found.")
    
    image = Image.open(image_path)
    image = ImageOps.exif_transpose(image)
    image = image.convert("RGB")
    image_np = np.array(image, dtype=np.float32) / 255.0
    image_tensor = torch.from_numpy(image_np).unsqueeze(0)
    return image_tensor, os.path.abspath(image_path)

def load_random_image_from_directory(directory: str, seed: int = 0):
    """Load a single random image from a directory based on seed"""
    directory = strip_path(directory)
    if not os.path.isdir(directory):
        raise FileNotFoundError(f"Directory '{directory}' cannot be found.")

    dir_files = get_sorted_dir_files_from_directory(
        directory,
        skip_first_images=0,
        select_every_nth=1,
        extensions=FolderOfImages.IMG_EXTENSIONS
    )

    if len(dir_files) == 0:
        raise FileNotFoundError(f"No image files in directory '{directory}'.")

    rng = random.Random(seed)
    selected_path = rng.choice(dir_files)
    return load_single_image(selected_path)


# Main Node Class
class LoadImagesFromDirectoryPath:
    """Load images from a directory path"""
    
    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "directory": ("STRING", {"placeholder": "X://path/to/images", "vhs_path_extensions": []}),
            },
            "optional": {
                "image_load_cap": ("INT", {"default": 0, "min": 0, "max": BIGMAX, "step": 1}),
                "skip_first_images": ("INT", {"default": 0, "min": 0, "max": BIGMAX, "step": 1}),
                "select_every_nth": ("INT", {"default": 1, "min": 1, "max": BIGMAX, "step": 1}),
                "meta_batch": ("VHS_BatchManager",),
            },
            "hidden": {
                "unique_id": "UNIQUE_ID"
            },
        }
    
    RETURN_TYPES = ("IMAGE", "MASK", "INT", "STRING")
    RETURN_NAMES = ("IMAGE", "MASK", "frame_count", "file_paths")
    OUTPUT_IS_LIST = (False, False, False, True)
    FUNCTION = "load_images"

    CATEGORY = "EasyFilePaths"

    def load_images(self, directory: str, **kwargs):
        directory = strip_path(directory)
        if directory is None or validate_load_images(directory) != True:
            raise Exception("directory is not valid: " + directory)

        return load_images(directory, **kwargs)
    
    @classmethod
    def IS_CHANGED(s, directory: str, **kwargs):
        if directory is None:
            return "input"
        return is_changed_load_images(directory, **kwargs)

    @classmethod
    def VALIDATE_INPUTS(s, directory: str, **kwargs):
        if directory is None:
            return True
        return validate_load_images(strip_path(directory))


class LoadImageFromPath:
    """Load a single image from a provided path"""
    
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "image_path": ("STRING", {"placeholder": "X://path/to/image.png", "vhs_path_extensions": []}),
            }
        }
    
    RETURN_TYPES = ("IMAGE", "STRING")
    RETURN_NAMES = ("IMAGE", "file_path")
    FUNCTION = "load_image"
    CATEGORY = "EasyFilePaths"
    
    def load_image(self, image_path: str):
        if image_path is None:
            raise ValueError("image_path is required.")
        image_tensor, abs_path = load_single_image(image_path)
        return (image_tensor, abs_path)
    
    @classmethod
    def IS_CHANGED(cls, image_path: str):
        if image_path is None:
            return "input"
        image_path = strip_path(image_path)
        if not os.path.isfile(image_path):
            return "missing"
        return calculate_file_hash(image_path)
    
    @classmethod
    def VALIDATE_INPUTS(cls, image_path: str):
        if image_path is None:
            return True
        image_path = strip_path(image_path)
        if not os.path.isfile(image_path):
            return f"Image '{image_path}' cannot be found."
        return True


class LoadRandomImageFromFolderPath:
    """Load a single random image from a directory using a seed"""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "directory": ("STRING", {"placeholder": "X://path/to/images", "vhs_path_extensions": []}),
                "seed": ("INT", {"default": 0, "min": 0, "max": BIGMAX, "step": 1}),
            }
        }

    RETURN_TYPES = ("IMAGE", "STRING")
    RETURN_NAMES = ("IMAGE", "file_path")
    FUNCTION = "load_random_image"
    CATEGORY = "EasyFilePaths"

    def load_random_image(self, directory: str, seed: int):
        images, file_path = load_random_image_from_directory(directory, seed)
        return (images, file_path)

    @classmethod
    def IS_CHANGED(cls, directory: str, seed: int, **kwargs):
        if directory is None:
            return "input"
        directory = strip_path(directory)
        if not os.path.isdir(directory):
            return "missing"
        digest = is_changed_load_images(directory, **kwargs)
        return f"{seed}:{digest}"

    @classmethod
    def VALIDATE_INPUTS(cls, directory: str, **kwargs):
        if directory is None:
            return True
        return validate_load_images(strip_path(directory))


# Export the node
NODE_CLASS_MAPPINGS = {
    "LoadImagesFromDirectoryPath": LoadImagesFromDirectoryPath,
    "LoadImageFromPath": LoadImageFromPath,
    "LoadRandomImageFromFolderPath": LoadRandomImageFromFolderPath,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "LoadImagesFromDirectoryPath": "Load Images From Directory Path",
    "LoadImageFromPath": "Load Image From Path",
    "LoadRandomImageFromFolderPath": "Load Random Image From Folder Path",
}

