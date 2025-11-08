import os
import json
from typing import List, Tuple

CONFIG_DIR = os.path.join(os.path.dirname(__file__), "configs")
REMOTE_CONFIG_DIR = "/runpod-volume/configs"
STORYLIST_CONFIG_FILENAME = "storylist_config.json"

def resolve_config_path(filename: str) -> str:
    """Resolve configuration file path, preferring remote directory when available."""
    if os.path.isdir(REMOTE_CONFIG_DIR):
        remote_path = os.path.join(REMOTE_CONFIG_DIR, filename)
        if os.path.exists(remote_path):
            return remote_path
    return os.path.join(CONFIG_DIR, filename)

def load_config():
    """Load configuration from remote or local storylist_config.json"""
    base_folder = ""
    story_pattern = "stories"
    config_path = resolve_config_path(STORYLIST_CONFIG_FILENAME)
    
    if os.path.exists(config_path):
        try:
            with open(config_path, 'r') as f:
                config = json.load(f)
                base_folder = config.get("base_folder", "")
                story_pattern = config.get("story_pattern", "stories")
        except Exception as e:
            print(f"Error loading storylist config: {e}")
    else:
        print("Storylist config file not found. Using defaults.")
    
    return base_folder, story_pattern

def load_users():
    """Load users from users.json"""
    users_path = os.path.join(os.path.dirname(__file__), "users.json")
    users = []
    
    if os.path.exists(users_path):
        try:
            with open(users_path, 'r') as f:
                users = json.load(f)
                if not isinstance(users, list):
                    users = []
        except Exception as e:
            print(f"Error loading users: {e}")
    else:
        print("Users file not found. Using defaults.")
        users = ["none"]
    
    # Ensure we always have at least one option
    if not users:
        users = ["none"]
    
    return users

def scan_stories(base_folder, story_pattern, verbose=False):
    """Scan the base folder for story directories"""
    story_paths = []
    
    if not base_folder:
        print("EasyFileName: No base_folder specified in config")
        return []
    
    if not os.path.exists(base_folder):
        print(f"EasyFileName: Base folder does not exist: {base_folder}")
        return []
    
    if verbose:
        print(f"EasyFileName: Scanning folder: {base_folder}")
        print(f"EasyFileName: Looking for pattern: {story_pattern}")
    
    # Walk through the base folder
    for root, dirs, files in os.walk(base_folder):
        # Check if current directory matches our story pattern
        if os.path.basename(root) == story_pattern:
            # Get the parent folder (character name)
            parent_dir = os.path.basename(os.path.dirname(root))
            
            # Check if there are subdirectories (these are the story folders)
            if dirs:
                for story_dir in dirs:
                    story_path = os.path.join(parent_dir, story_pattern, story_dir).replace(os.sep, '\\')
                    story_paths.append(story_path)
    
    # Remove duplicates and sort
    story_paths = sorted(list(set(story_paths)))
    
    if verbose:
        print(f"EasyFileName: Found {len(story_paths)} story paths")
        for path in story_paths:
            print(f"  - {path}")
    
    # Add a default "none" option if no stories found
    if not story_paths:
        story_paths = ["none"]
    
    return story_paths

# Cache for story list
_story_list_cache = []
_last_scan_time = 0
_verbose = True  # Set to False to reduce console output

def get_story_list():
    """Get the list of story paths for the dropdown, recalculating if needed"""
    global _story_list_cache, _last_scan_time
    
    # Only print verbose output on first load
    verbose = _verbose if len(_story_list_cache) == 0 else False
    
    # Reload config and rescan on each call (supports hot reload)
    base_folder, story_pattern = load_config()
    _story_list_cache = scan_stories(base_folder, story_pattern, verbose=verbose)
    
    # Add placeholder at the beginning to require user selection
    placeholder = "PLEASE SELECT A STORY"
    if _story_list_cache and _story_list_cache[0] != placeholder:
        _story_list_cache.insert(0, placeholder)
    
    return _story_list_cache

def get_user_list():
    """Get the list of users from users.json, reloading on each call"""
    user_list = load_users()
    
    # Add placeholder at the beginning to require user selection
    placeholder = "PLEASE SELECT A USER"
    if user_list and user_list[0] != placeholder:
        user_list.insert(0, placeholder)
    
    return user_list

class EasyFileNameNode:
    """
    A custom node that populates a dropdown with story paths from a configured base folder.
    Outputs a string path like 'bubble\\stories\\sailing'
    """
    
    @classmethod
    def INPUT_TYPES(cls):
        """
        Define the input types for the node.
        Returns the input schema with dropdowns for story paths and users.
        This is called when the node is created or refreshed.
        """
        # Recalculate both lists each time INPUT_TYPES is called
        # This allows the node to refresh without restarting ComfyUI
        story_list = get_story_list()
        user_list = get_user_list()
        
        return {
            "required": {
                "story_path": (story_list, {
                    "default": story_list[0] if story_list else "PLEASE SELECT A STORY"
                }),
                "user": (user_list, {
                    "default": user_list[0] if user_list else "PLEASE SELECT A USER"
                })
            }
        }
    
    RETURN_TYPES = ("STRING", "STRING", "STRING")
    RETURN_NAMES = ("relative_path", "absolute_path", "user")
    FUNCTION = "process"
    CATEGORY = "EasyFilePaths"
    DESCRIPTION = "Output relative and absolute file paths based on selected story and user"
    
    def process(self, story_path, user):
        """Process the selected story path and user, output paths"""
        # Check if user hasn't configured the node
        if story_path == "PLEASE SELECT A STORY" or story_path == "none":
            raise ValueError("Please select a story from the 'story_path' dropdown. The node has not been configured.")
        
        if user == "PLEASE SELECT A USER" or user == "none":
            raise ValueError("Please select a user from the 'user' dropdown. The node has not been configured.")
        
        # Get the base folder from config
        base_folder, _ = load_config()
        
        # Convert backslashes to forward slashes for joining, then to native separators
        # The story_path is in format like "bubble\stories\sailing"
        # We need to join it with base_folder
        normalized_story = story_path.replace('\\', os.sep)
        absolute_path = os.path.join(base_folder, normalized_story)
        
        # Normalize the path (resolve any . or .. components)
        absolute_path = os.path.normpath(absolute_path)
        
        # Return just the user name
        user_name = user if user else ""
        
        return (story_path, absolute_path, user_name)

# Export the node registration
NODE_CLASS_MAPPINGS = {
    "EasyFileName": EasyFileNameNode
}

# Export the node display names
NODE_DISPLAY_NAME_MAPPINGS = {
    "EasyFileName": "Easy File Name"
}
