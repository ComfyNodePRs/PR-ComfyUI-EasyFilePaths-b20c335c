import json
import os
from pathlib import Path

import numpy as np
import torch
import torchvision.transforms.functional as F
from PIL import Image
from PIL.PngImagePlugin import PngInfo


def save_image(img: torch.Tensor, path, prompt=None, extra_pnginfo: dict = None):
    """Save a single image tensor to disk with optional metadata."""
    path = str(path)

    if len(img.shape) != 3:
        raise ValueError(f"can't take image batch as input, got {img.shape[0]} images")

    img = img.permute(2, 0, 1)
    if img.shape[0] not in (3, 4):
        raise ValueError(
            f"image must have 3 or 4 channels, but got {img.shape[0]} channels"
        )

    img = img.clamp(0, 1)
    img = F.to_pil_image(img)

    metadata = PngInfo()

    if prompt is not None:
        metadata.add_text("prompt", json.dumps(prompt))

    if extra_pnginfo is not None:
        for k, v in extra_pnginfo.items():
            metadata.add_text(k, json.dumps(v))

    img.save(path, pnginfo=metadata, compress_level=4)

    subfolder, filename = os.path.split(path)

    return {"filename": filename, "subfolder": subfolder, "type": "output"}


class ImageSaveToPath:
    """Save images to specified file paths with optional metadata.
    
    Supports:
    - Single path + single image: saves to that path
    - Single path + multiple images: saves with -0, -1, -2 suffixes
    - Multiple paths + multiple images: saves each image to corresponding path
    """
    
    CATEGORY = "EasyFilePaths"
    
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "path": ("STRING", {
                    "default": "./image.png",
                    "multiline": True,
                }),
                "image": ("IMAGE",),
                "overwrite": (("false", "true"), {"default": "true"}),
            },
            "hidden": {"prompt": "PROMPT", "extra_pnginfo": "EXTRA_PNGINFO"},
        }
    
    RETURN_TYPES = ()
    OUTPUT_NODE = True
    FUNCTION = "execute"

    def execute(
        self,
        path,
        image: torch.Tensor,
        overwrite: str,
        prompt=None,
        extra_pnginfo=None,
    ):
        assert isinstance(image, torch.Tensor)
        assert isinstance(overwrite, str)

        overwrite: bool = overwrite == "true"
        
        # Handle path input - can be string or list
        if isinstance(path, str):
            # Parse paths - split by newlines and filter empty lines
            paths = [p.strip() for p in path.splitlines()]
            paths = [p for p in paths if len(p) > 0]
        elif isinstance(path, list):
            # Path is already a list (from another node output)
            paths = [str(p).strip() for p in path]
            paths = [p for p in paths if len(p) > 0]
        else:
            raise TypeError(f"Path must be a string or list, got {type(path)}")
        
        if len(paths) == 0:
            raise ValueError("No valid paths provided")
        
        num_images = image.shape[0]
        num_paths = len(paths)
        
        # Case 1: Single path provided
        if num_paths == 1:
            single_path = Path(paths[0])
            
            # Create parent directory if needed
            single_path.parent.mkdir(parents=True, exist_ok=True)
            
            if num_images == 1:
                # Single path + single image
                if not overwrite and single_path.exists():
                    return ()
                save_image(
                    image[0],
                    single_path,
                    prompt=prompt,
                    extra_pnginfo=extra_pnginfo,
                )
            else:
                # Single path + multiple images - add suffixes
                for i, img in enumerate(image):
                    subpath = single_path.with_stem(f"{single_path.stem}-{i}")
                    if not overwrite and subpath.exists():
                        continue
                    subpath.parent.mkdir(parents=True, exist_ok=True)
                    save_image(
                        img,
                        subpath,
                        prompt=prompt,
                        extra_pnginfo=extra_pnginfo,
                    )
        
        # Case 2: Multiple paths provided
        else:
            if num_paths != num_images:
                raise ValueError(
                    f"Number of paths ({num_paths}) must match number of images ({num_images})"
                )
            
            # Save each image to its corresponding path
            for img, path_str in zip(image, paths):
                file_path = Path(path_str)
                
                if not overwrite and file_path.exists():
                    continue
                
                # Create parent directory if needed
                file_path.parent.mkdir(parents=True, exist_ok=True)
                
                save_image(
                    img,
                    file_path,
                    prompt=prompt,
                    extra_pnginfo=extra_pnginfo,
                )

        return ()


# Node mappings for ComfyUI
NODE_CLASS_MAPPINGS = {
    "ImageSaveToPath": ImageSaveToPath
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "ImageSaveToPath": "Image Save To Path"
}

