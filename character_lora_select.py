import os
import json
from typing import List, Tuple


def load_character_config():
    """Load character configuration from character_config.json"""
    config_path = os.path.join(os.path.dirname(__file__), "character_config.json")
    character_folder = ""
    character_loras = {}
    
    if os.path.exists(config_path):
        try:
            with open(config_path, 'r') as f:
                config = json.load(f)
                character_folder = config.get("character_folder", "")
                character_loras = config.get("character_loras", {})
        except Exception as e:
            print(f"Error loading character config: {e}")
    else:
        print("Character config file not found. Using defaults.")
    
    return character_folder, character_loras


def scan_character_folders(character_folder, verbose=False):
    """Scan the character folder and return list of character names"""
    character_names = []
    
    if not character_folder:
        print("CharacterLoraSelect: No character_folder specified in config")
        return []
    
    if not os.path.exists(character_folder):
        print(f"CharacterLoraSelect: Character folder does not exist: {character_folder}")
        return []
    
    if verbose:
        print(f"CharacterLoraSelect: Scanning folder: {character_folder}")
    
    # Get all subdirectories in the character folder
    try:
        items = os.listdir(character_folder)
        for item in items:
            item_path = os.path.join(character_folder, item)
            if os.path.isdir(item_path):
                character_names.append(item)
    except Exception as e:
        print(f"CharacterLoraSelect: Error scanning folder: {e}")
        return []
    
    # Sort alphabetically
    character_names = sorted(character_names)
    
    if verbose:
        print(f"CharacterLoraSelect: Found {len(character_names)} characters")
        for name in character_names:
            print(f"  - {name}")
    
    # Add a default "none" option if no characters found
    if not character_names:
        character_names = ["none"]
    
    return character_names


# Cache for character list
_character_list_cache = []
_verbose = True  # Set to False to reduce console output


def get_character_list():
    """Get the list of character names for the dropdown"""
    global _character_list_cache, _verbose
    
    # Only print verbose output on first load
    verbose = _verbose if len(_character_list_cache) == 0 else False
    
    # Reload config and rescan on each call (supports hot reload)
    character_folder, _ = load_character_config()
    _character_list_cache = scan_character_folders(character_folder, verbose=verbose)
    
    # Add placeholder at the beginning to require user selection
    placeholder = "PLEASE SELECT A CHARACTER"
    if _character_list_cache and _character_list_cache[0] != placeholder:
        _character_list_cache.insert(0, placeholder)
    
    return _character_list_cache


class CharacterLoraSelectNode:
    """
    A custom node that auto-detects characters from a folder and outputs
    pre-configured lora file names for easy character loading.
    """
    
    @classmethod
    def INPUT_TYPES(cls):
        """Define the input types for the node"""
        character_list = get_character_list()
        
        return {
            "required": {
                "character": (character_list, {
                    "default": character_list[0] if character_list else "PLEASE SELECT A CHARACTER"
                })
            }
        }
    
    RETURN_TYPES = ("STRING", "STRING", "STRING", "STRING")
    RETURN_NAMES = ("lora_sdxl", "lora_qwen", "lora_chroma", "character_name")
    FUNCTION = "process"
    CATEGORY = "EasyFilePaths"
    DESCRIPTION = "Select a character and automatically load pre-configured lora file names"
    
    def process(self, character):
        """Process the selected character and return configured lora names"""
        # Check if user hasn't configured the node
        if character == "PLEASE SELECT A CHARACTER" or character == "none":
            raise ValueError("Please select a character from the dropdown. The node has not been configured.")
        
        # Load the character lora mappings
        _, character_loras = load_character_config()
        
        # Check if the selected character has lora configuration
        if character not in character_loras:
            raise ValueError(f"Character '{character}' is not configured in character_config.json. "
                           f"Please add lora mappings for this character.")
        
        # Get the lora configuration for this character
        lora_config = character_loras[character]
        
        # Extract configured lora names
        lora_sdxl = lora_config.get("lora_sdxl", "")
        lora_qwen = lora_config.get("lora_qwen", "")
        lora_chroma = lora_config.get("lora_chroma", "")
        
        # Validate that loras are configured
        if not lora_sdxl:
            print(f"Warning: No lora_sdxl configured for character '{character}'")
        if not lora_qwen:
            print(f"Warning: No lora_qwen configured for character '{character}'")
        if not lora_chroma:
            print(f"Warning: No lora_chroma configured for character '{character}'")

        return (lora_sdxl, lora_qwen, lora_chroma, character)


# Export the node registration
NODE_CLASS_MAPPINGS = {
    "CharacterLoraSelect": CharacterLoraSelectNode
}

# Export the node display names
NODE_DISPLAY_NAME_MAPPINGS = {
    "CharacterLoraSelect": "Character Lora Select"
}

