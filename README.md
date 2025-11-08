# Easy File Namer - ComfyUI Custom Node

Custom ComfyUI nodes that automatically populate dropdowns based on your folder structure and user configuration, making it easy to generate consistent file names.

## Available Nodes

This package includes four nodes:
1. **Easy File Name** - Full path and user selection with multiple outputs
2. **User Select** - Simple user-only selection node
3. **Load Images From Directory Path** - Load images from a directory path with advanced options
4. **Character Lora Select** - Auto-detect characters and load pre-configured lora file names

## Features

- **Automatic Dropdown Population**: Scans your configured folder structure and populates dropdowns with available paths
- **User Selection**: Second dropdown for user selection from configurable user list
- **Configurable**: Edit `config.json` for paths and `users.json` for users
- **Three Outputs**: Outputs relative paths, absolute paths, and user names
- **Safety Validation**: Node errors if not properly configured - no accidental missing selections
- **No Manual Entry**: No need to type paths manually - just select from the dropdowns
- **Hot Reload**: Changes to config are picked up when you add/refresh the node - no restart needed

## Installation

1. Place this folder in your ComfyUI `custom_nodes` directory:
   ```
   ComfyUI/custom_nodes/easy_filenamer/
   ```

2. Restart ComfyUI

## Configuration

### Paths Configuration (`config.json`)

Edit the `config.json` file in this folder. **Use absolute paths** for the `base_folder`:

```json
{
  "base_folder": "X:\\ComfyUI\\custom_nodes\\easy_filenamer\\example folders\\characters",
  "story_pattern": "stories"
}
```

- **base_folder**: **Use an absolute path** to the folder you want to scan (e.g., `X:\\path\\to\\characters`)
- **story_pattern**: The folder name pattern to look for (default: "stories")

### Users Configuration (`users.json`)

Edit the `users.json` file to configure available users:

```json
[
  "admin",
  "editor",
  "writer"
]
```

Simply list the user names as an array. Users can be anything: usernames, categories, tags, etc.

## Usage

### Easy File Name Node

1. Find the "Easy File Name" node in the utility category
2. Add it to your workflow
3. Select a story path from the first dropdown
4. Select a user from the second dropdown
5. Connect the outputs as needed

### User Select Node

1. Find the "User Select" node in the utility category
2. Add it to your workflow
3. Select a user from the dropdown
4. Connect the output as needed

The User Select node is a simplified version that only provides user selection - useful when you only need the user name without path selection.

### Easy File Name Node - Inputs

- **story_path**: Dropdown populated from your folder structure (e.g., `bubble\stories\sailing`)
  - **⚠️ IMPORTANT**: The dropdown defaults to "PLEASE SELECT A STORY" - you must choose a value!
- **user**: Dropdown populated from `users.json` (e.g., `admin`, `editor`, `writer`)
  - **⚠️ IMPORTANT**: The dropdown defaults to "PLEASE SELECT A USER" - you must choose a value!

**Note**: The node will raise an error if you try to execute it without selecting values from both dropdowns.

### Easy File Name Node - Outputs

- **relative_path**: Clean relative path string (e.g., `bubble\stories\sailing`)
- **absolute_path**: Full absolute path (e.g., `X:\ComfyUI\custom_nodes\easy_filenamer\example folders\characters\bubble\stories\sailing`)
- **user**: The selected user name (e.g., `admin`)

You can combine the `user` and `relative_path` outputs to create file names with user prefixes.

### User Select Node - Inputs

- **user**: Dropdown populated from `users.json` (e.g., `admin`, `editor`, `writer`)
  - **⚠️ IMPORTANT**: The dropdown defaults to "PLEASE SELECT A USER" - you must choose a value!

### User Select Node - Outputs

- **user**: The selected user name (e.g., `admin`)

## Folder Structure Example

Based on this structure:
```
example folders/
  characters/
    bubble/
      stories/
        sailing/
    amy/
      stories/
        road trip/
```

The node will populate with these options:
- `bubble\stories\sailing`
- `amy\stories\road trip`

The output will be a string in this format, ready to use for file naming.

## How It Works

1. When the node is added to your workflow, it reads the `config.json` file
2. It scans the `base_folder` looking for directories matching `story_pattern`
3. For each story found, it constructs a path like `{character}\{story_pattern}\{story_name}`
4. These paths are populated into the dropdown
5. When you select a path, it outputs both:
   - The relative path (for display/naming)
   - The absolute path (for file operations)

### Refreshing the Node

Changes to `config.json` and `users.json` are picked up automatically:
- **Delete** the existing Easy File Name node from your workflow
- **Add** a new Easy File Name node
- Both dropdowns will now reflect the latest configuration

No need to restart ComfyUI!

## Load Images From Directory Path Node

This node loads a batch of images from a directory path. It's a standalone version extracted from the Video Helper Suite with no dependencies on that extension.

### Inputs

- **directory** (required): Full path to the directory containing images (e.g., `X:/path/to/images`)
- **image_load_cap** (optional): Maximum number of images to load (0 = load all)
- **skip_first_images** (optional): Number of images to skip from the beginning
- **select_every_nth** (optional): Load every Nth image (e.g., 2 = load every 2nd image)
- **meta_batch** (optional): VHS_BatchManager for advanced batch processing

### Outputs

- **IMAGE**: Batch of loaded images as tensors
- **MASK**: Alpha channel masks (if images have transparency)
- **frame_count**: Number of images loaded
- **file_paths**: List of strings containing the full path to each loaded image file

### Features

- **Automatic Size Normalization**: All images are resized to the most common dimensions in the batch
- **Alpha Channel Support**: Automatically detects and processes transparency
- **Progress Bar**: Shows loading progress in ComfyUI
- **File Caching**: Uses file hashes to detect when directory contents change
- **Filtering Options**: Skip images, limit count, or select at intervals

### Usage Example

1. Add the "Load Images From Directory Path" node to your workflow
2. Enter the full path to your image directory (e.g., `X:/renders/output`)
3. Optionally configure loading parameters:
   - Set `image_load_cap` to 100 to load only the first 100 images
   - Set `skip_first_images` to 10 to skip the first 10 images
   - Set `select_every_nth` to 2 to load every other image
4. Connect the IMAGE output to your processing nodes

The node will automatically handle different image sizes, formats, and orientations.

## Character Lora Select Node

This node automatically detects characters from a configured folder and outputs pre-configured lora file names for easy character loading. Perfect for managing multiple character loras across different models.

### Configuration (`character_config.json`)

**Easy Way**: Open `character_config_editor.html` in your browser for a visual editor with search and live preview!

**Manual Way**: Edit the `character_config.json` file to configure your character folder and lora mappings:

```json
{
  "character_folder": "X:\\path\\to\\characters",
  "character_loras": {
    "bubble": {
      "lora_sdxl": "bubble_loraSDXL.safetensors",
      "lora_qwen": "bubble_loraQWEN.safetensors"
    },
    "sophie": {
      "lora_sdxl": "sophie_loraSDXL.safetensors",
      "lora_qwen": "sophie_loraQWEN.safetensors"
    }
  }
}
```

- **character_folder**: Absolute path to the folder containing your character subdirectories
- **character_loras**: Object mapping character names to their lora files
  - Each character has two lora entries: `lora_sdxl` and `lora_qwen`
  - Use just the filename (e.g., `"bubble_loraSDXL.safetensors"`)

### How It Works

1. The node scans the `character_folder` and finds all subdirectories
2. Each subdirectory name becomes a character option in the dropdown
3. When you select a character, the node looks up that character in `character_loras`
4. It outputs the two configured lora filenames as strings

### Folder Structure Example

```
X:\path\to\characters\
  bubble\
    (character files)
  sophie\
    (character files)
  amy\
    (character files)
```

The dropdown will show: **bubble**, **sophie**, **amy**

### Inputs

- **character**: Dropdown populated with character names from your character folder
  - **⚠️ IMPORTANT**: Defaults to "PLEASE SELECT A CHARACTER" - you must choose a value!

### Outputs

- **lora_sdxl**: The configured SDXL lora filename for the selected character (STRING)
- **lora_qwen**: The configured QWEN lora filename for the selected character (STRING)

### Usage Example

1. Add the "Character Lora Select" node to your workflow
2. Select a character from the dropdown (e.g., "bubble")
3. Connect the outputs:
   - `lora_sdxl` → to your SDXL lora loader node
   - `lora_qwen` → to your QWEN lora loader node
4. The lora loaders will receive the pre-configured filenames

### Benefits

- **No Manual Entry**: Select characters from a dropdown instead of typing lora names
- **Centralized Configuration**: Manage all character-lora mappings in one config file
- **Auto-Discovery**: Automatically detects new characters when they're added to the folder
- **Multi-Model Support**: Configure different loras for different models (SDXL, QWEN, etc.)
- **Hot Reload**: Changes to the config are picked up when you refresh the node

### Notes

- The node only outputs the lora filenames as strings - you still need lora loader nodes to actually load them
- Both lora fields are optional - if a character doesn't need a particular lora, you can leave it as an empty string
- Character names in the config must match the folder names exactly (case-sensitive)

### HTML Config Editor

The `character_config_editor.html` file provides a visual interface for editing your character configurations:

**Features:**
- 📁 **Load JSON**: Start by loading your existing `character_config.json` file
- 🖱️ **Drag & Drop**: Drag the JSON file directly onto the upload area
- ➕ **Add Characters**: Easily add new character entries with one click
- 🗑️ **Delete Characters**: Remove characters you don't need anymore
- 🔍 **Search**: Quickly find characters by name
- 📊 **Statistics**: See how many characters are configured vs empty
- 🌙 **Dark Mode**: Beautiful dark theme that's easy on the eyes
- 🎨 **Modern UI**: Responsive design with smooth animations
- 📋 **Copy to Clipboard**: One-click copy of the generated JSON
- ✅ **Live Preview**: See the JSON output update in real-time
- 🧹 **Clear All**: Quick reset button for all fields
- 🔄 **Reload**: Switch to a different config file without closing the editor
- ⌨️ **Keyboard Support**: Press Enter to quickly add new characters

**How to Use:**
1. Open `character_config_editor.html` in any web browser
2. **Load your `character_config.json`** file by clicking the upload area or dragging the file
3. The editor will populate with all characters from your config
4. **Add new characters**: Type a name in the text field and click "Add Character" (or press Enter)
5. **Edit lora paths**: Fill in or edit the lora filenames for each character
6. **Delete characters**: Click the "Delete" button on any character card you want to remove
7. Click "Generate JSON" to see the updated output
8. Click "Copy to Clipboard"
9. Paste the JSON back into `character_config.json` and save

**Tips:**
- The editor dynamically loads from your JSON file, so it works with any number of characters
- New characters are automatically highlighted in green and scrolled into view
- If you try to add a duplicate character, it will scroll to the existing one
- All your existing data is preserved when loading the file

## Easy Lora Loader Node

A forgiving LoRA loader that takes a free-form string and resolves it to the first matching LoRA in your ComfyUI `loras` paths.

### Inputs

- `model` (MODEL): The base model input
- `lora_hint` (STRING): A free-form hint, e.g. `sarah.safetensors` or `sarah`
- `strength_model` (FLOAT): LoRA strength for the model branch (default 1.0)

### Matching Rules (case-insensitive)

1. Exact match with listed LoRA path (as shown by ComfyUI)
2. Endswith match (e.g. `.../sarah.safetensors` endswith `sarah.safetensors`)
3. Contains match (fallback)

Conveniences:
- If no extension in the hint, tries `name.safetensors` then `name.pt`
- Backslashes are normalized to forward slashes
- If multiple matches, the first is used and a warning is printed

### Outputs

- `MODEL`: The model with the resolved LoRA applied (clip strength 0)
- `lora_full_path` (STRING): The absolute full path to the resolved LoRA file

### Example

- Input: `lora_hint = "sarah.safetensors"`
- Actual LoRA path on disk: `.../loras/characters/red/sarah.safetensors`
- Result: The node resolves and loads that LoRA, and outputs its absolute path

## Easy UNET Loader Node

A forgiving UNET loader that takes a free-form string and resolves it to the first matching diffusion model in your ComfyUI `diffusion_models` paths.

### Inputs

- `unet_hint` (STRING): A free-form hint, e.g. `realisticVision.safetensors` or `realisticVision`
- `weight_dtype` (choice): `default`, `fp8_e4m3fn`, `fp8_e4m3fn_fast`, `fp8_e5m2`

### Matching Rules (case-insensitive)

1. Exact match with listed model path (as shown by ComfyUI)
2. Endswith match (e.g. `.../foo/rv.safetensors` endswith `rv.safetensors`)
3. Contains match (fallback)

Conveniences:
- If no extension in the hint, tries `name.safetensors`, then `name.ckpt`, then `name.pt`
- Backslashes are normalized to forward slashes
- If multiple matches, the first is used and a warning is printed

### Outputs

- `MODEL`: The loaded UNET diffusion model
- `unet_full_path` (STRING): The absolute full path to the resolved model file

### Example

- Input: `unet_hint = "realisticVision"`
- Actual model path on disk: `.../diffusion_models/realisticVision_v6.0.safetensors`
- Result: The node resolves and loads that model, and outputs its absolute path

## Easy Checkpoint Loader Node

A forgiving checkpoint loader that accepts a free-form checkpoint hint, resolves the first match, and loads the checkpoint. If supported by your ComfyUI version, the config is guessed automatically.

### Inputs

- `ckpt_hint` (STRING): Free-form hint for the checkpoint, e.g. `sdxl.safetensors` or `sdxl`

### Matching Rules (case-insensitive)

1. Exact match with listed file path (as shown by ComfyUI)
2. Endswith match (e.g. `.../checkpoints/sdxl.safetensors` endswith `sdxl.safetensors`)
3. Contains match (fallback)

Conveniences:
- If `ckpt_hint` has no extension, tries `.safetensors`, then `.ckpt`, then `.pt`
- Backslashes are normalized to forward slashes
- If multiple matches, the first is used and a warning is printed

### Outputs

- `MODEL`: The loaded base model
- `CLIP`: The loaded CLIP model
- `VAE`: The loaded VAE
- `ckpt_full_path` (STRING): Absolute path to the resolved checkpoint file

### Example

- Input: `ckpt_hint = "sdxl"`
- Actual file on disk: `.../checkpoints/sdxl_v1.safetensors`
- Result: The node resolves and loads the checkpoint, and outputs the checkpoint absolute path

## Easy CLIP Loader Node

A forgiving CLIP/text encoder loader that takes a free-form hint and resolves it to the first matching text encoder.

### Inputs

- `clip_hint` (STRING): A free-form hint, e.g. `t5_xxl.safetensors` or `mochi_t5`
- `type` (choice): Selects the CLIP type (e.g. `stable_diffusion`, `sd3`, `mochi`, etc.)
- `device` (choice, advanced): `default` or `cpu` to force CPU loading

### Matching Rules (case-insensitive)

1. Exact match with listed text encoder path (as shown by ComfyUI)
2. Endswith match (e.g. `.../text_encoders/t5_xxl.safetensors` endswith `t5_xxl.safetensors`)
3. Contains match (fallback)

Conveniences:
- If no extension in the hint, tries `.safetensors`, then `.pt`, then `.bin`
- Backslashes are normalized to forward slashes
- If multiple matches, the first is used and a warning is printed

### Outputs

- `CLIP`: The loaded text encoder
- `clip_full_path` (STRING): Absolute path to the resolved text encoder file

### Example

- Input: `clip_hint = "t5_xxl"`
- Actual file on disk: `.../text_encoders/t5_xxl.safetensors`
- Result: The node resolves and loads the text encoder, and outputs its absolute path

## Easy VAE Loader Node

A forgiving VAE loader that accepts a free-form hint and resolves it to the first matching VAE option from the standard VAE list (including special options like `taesd`, `taesdxl`, `taesd3`, `taef1`, and `pixel_space`).

### Inputs

- `vae_hint` (STRING): A free-form hint, e.g. `sdxl_vae.safetensors` or `taesdxl` or `pixel_space`

### Matching Rules (case-insensitive)

1. Exact match with listed VAE option (as shown by ComfyUI)
2. Endswith match (for file-backed VAEs, e.g. `.../vae/sdxl_vae.safetensors` endswith `sdxl_vae.safetensors`)
3. Contains match (fallback)

Conveniences:
- If no extension in the hint, tries `.safetensors`, then `.pt`, then `.ckpt`
- Backslashes are normalized to forward slashes
- If multiple matches, the first is used and a warning is printed

### Outputs

- `VAE`: The loaded VAE
- `vae_full_path` (STRING): Absolute path if file-backed; empty for virtual options like `pixel_space`/`taesd*`

### Example

- Input: `vae_hint = "sdxl_vae"`
- Actual file on disk: `.../vae/sdxl_vae.safetensors`
- Result: The node resolves and loads the VAE, and outputs its absolute path