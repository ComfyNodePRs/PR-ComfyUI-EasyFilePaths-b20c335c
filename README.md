# Easy File Namer - ComfyUI Custom Node

Custom ComfyUI nodes that automatically populate dropdowns based on your folder structure and user configuration, making it easy to generate consistent file names.

## Available Nodes

This package includes two nodes:
1. **Easy File Name** - Full path and user selection with multiple outputs
2. **User Select** - Simple user-only selection node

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
