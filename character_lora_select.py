import os
import json


CONFIG_DIR = os.path.join(os.path.dirname(__file__), "configs")
REMOTE_CONFIG_DIR = "/runpod-volume/configs"
CHARACTER_CONFIG_FILENAME = "character_config.json"


def resolve_character_config_path():
    """Resolve character config path, preferring remote directory when available."""
    if os.path.isdir(REMOTE_CONFIG_DIR):
        remote_path = os.path.join(REMOTE_CONFIG_DIR, CHARACTER_CONFIG_FILENAME)
        if os.path.exists(remote_path):
            return remote_path
    return os.path.join(CONFIG_DIR, CHARACTER_CONFIG_FILENAME)


def load_character_config():
    """Load character configuration from configs/character_config.json"""
    config_path = resolve_character_config_path()
    character_loras = {}
    
    if os.path.exists(config_path):
        try:
            with open(config_path, 'r') as f:
                config = json.load(f)
                character_loras = config.get("character_loras", {})
        except Exception as e:
            print(f"Error loading character config: {e}")
    else:
        print("Character config file not found. Using defaults.")
    
    return character_loras


# Cache for character list
_character_list_cache = []
_verbose = True  # Set to False to reduce console output


def get_character_list():
    """Get the list of character names for the dropdown"""
    global _character_list_cache, _verbose
    
    # Reload config and rebuild on each call (supports hot reload)
    character_loras = load_character_config()
    character_names = sorted(character_loras.keys()) if character_loras else []
    
    if not character_names:
        if _verbose and len(_character_list_cache) == 0:
            print("CharacterLoraSelect: No character_loras configured in character_config.json")
        character_names = ["none"]
    else:
        if _verbose and len(_character_list_cache) == 0:
            print(f"CharacterLoraSelect: Loaded {len(character_names)} characters from character_config.json")
            for name in character_names:
                print(f"  - {name}")
    
    _character_list_cache = character_names
    
    # Add placeholder at the beginning to require user selection
    placeholder = "PLEASE SELECT A CHARACTER"
    if _character_list_cache and _character_list_cache[0] != placeholder:
        _character_list_cache.insert(0, placeholder)
    
    return _character_list_cache


class CharacterLoraSelectNode:
    """
    A custom node that auto-detects characters from the configuration and outputs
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
    RETURN_TYPES = ("STRING", "FLOAT", "STRING", "FLOAT", "STRING", "FLOAT", "STRING", "STRING")
    RETURN_NAMES = (
        "lora_sdxl",
        "power_sdxl",
        "lora_qwen",
        "power_qwen",
        "lora_chroma",
        "power_chroma",
        "character_prompt",
        "character_name",
    )
    FUNCTION = "process"
    CATEGORY = "EasyFilePaths"
    DESCRIPTION = "Select a character and automatically load pre-configured lora file names"
    
    def process(self, character):
        """Process the selected character and return configured lora names"""
        # Check if user hasn't configured the node
        if character == "PLEASE SELECT A CHARACTER" or character == "none":
            raise ValueError("Please select a character from the dropdown. The node has not been configured.")
        
        # Load the character lora mappings
        character_loras = load_character_config()
        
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
        character_prompt = lora_config.get("character_prompt", "")
        
        def parse_power(value, key):
            try:
                return float(value)
            except (TypeError, ValueError):
                print(f"Warning: Invalid {key} configured for character '{character}'. Defaulting to 1.0.")
                return 1.0
        
        power_sdxl = parse_power(lora_config.get("power_sdxl", 1.0), "power_sdxl")
        power_qwen = parse_power(lora_config.get("power_qwen", 1.0), "power_qwen")
        power_chroma = parse_power(lora_config.get("power_chroma", 1.0), "power_chroma")
        
        # Validate that loras are configured
        if not lora_sdxl:
            print(f"Warning: No lora_sdxl configured for character '{character}'")
        if not lora_qwen:
            print(f"Warning: No lora_qwen configured for character '{character}'")
        if not lora_chroma:
            print(f"Warning: No lora_chroma configured for character '{character}'")
        if not character_prompt:
            print(f"Warning: No character_prompt configured for character '{character}'")

        return (
            lora_sdxl,
            power_sdxl,
            lora_qwen,
            power_qwen,
            lora_chroma,
            power_chroma,
            character_prompt,
            character,
        )


# Export the node registration
NODE_CLASS_MAPPINGS = {
    "CharacterLoraSelect": CharacterLoraSelectNode
}

# Export the node display names
NODE_DISPLAY_NAME_MAPPINGS = {
    "CharacterLoraSelect": "Character Lora Select"
}

