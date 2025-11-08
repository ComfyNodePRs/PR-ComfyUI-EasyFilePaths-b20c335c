import os
import json


CONFIG_DIR = os.path.join(os.path.dirname(__file__), "configs")
REMOTE_CONFIG_DIR = "/runpod-volume/configs"
ACTION_CONFIG_FILENAME = "action_config.json"


def resolve_action_config_path():
    """Resolve action config path, preferring remote directory when available."""
    if os.path.isdir(REMOTE_CONFIG_DIR):
        remote_path = os.path.join(REMOTE_CONFIG_DIR, ACTION_CONFIG_FILENAME)
        if os.path.exists(remote_path):
            return remote_path
    return os.path.join(CONFIG_DIR, ACTION_CONFIG_FILENAME)


def load_action_section(section_name):
    """Load a specific action section from configs/action_config.json."""
    action_loras = {}
    
    config_path = resolve_action_config_path()
    
    if os.path.exists(config_path):
        try:
            with open(config_path, 'r') as f:
                config = json.load(f)
                action_loras = config.get(section_name, {})
        except Exception as e:
            print(f"Error loading action config section '{section_name}': {e}")
    else:
        print(f"Action config file '{config_path}' not found. Using defaults.")
    
    return action_loras


def get_action_list(section_name, placeholder):
    """Get the list of action names for the dropdown."""
    action_loras = load_action_section(section_name)
    action_list = sorted(list(action_loras.keys()))
    
    if not action_list:
        action_list = ["none"]
    
    if action_list and action_list[0] != placeholder:
        action_list.insert(0, placeholder)
    
    return action_list


class WanActionSelectNode:
    """
    Action selector for WAN workflows.
    Outputs two configured LoRA names per action.
    """
    
    SECTION_NAME = "wan_actions"
    PLACEHOLDER = "PLEASE SELECT A WAN ACTION"
    
    @classmethod
    def INPUT_TYPES(cls):
        action_list = get_action_list(cls.SECTION_NAME, cls.PLACEHOLDER)
        return {
            "required": {
                "action": (action_list, {
                    "default": action_list[0] if action_list else cls.PLACEHOLDER
                })
            }
        }
    
    RETURN_TYPES = ("STRING", "STRING", "BOOLEAN")
    RETURN_NAMES = ("primary_lora", "secondary_lora", "has_selection")
    FUNCTION = "process"
    CATEGORY = "EasyFilePaths"
    DESCRIPTION = "Select a WAN action and output two pre-configured lora names."
    
    def process(self, action):
        if action in (self.PLACEHOLDER, "none"):
            raise ValueError("Please select a WAN action from the dropdown. The node has not been configured.")
        
        action_loras = load_action_section(self.SECTION_NAME)
        if action not in action_loras:
            raise ValueError(
                f"Action '{action}' is not configured in section '{self.SECTION_NAME}' of {resolve_action_config_path()}. "
                "Please add a lora mapping for this action."
            )
        
        config = action_loras[action]
        if not isinstance(config, dict):
            raise ValueError(
                f"Action '{action}' configuration must be an object with 'primary_lora' and 'secondary_lora'."
            )
        
        primary_lora = config.get("primary_lora", "")
        secondary_lora = config.get("secondary_lora", "")
        
        if not primary_lora:
            print(f"Warning: No primary_lora configured for WAN action '{action}'")
        if not secondary_lora:
            print(f"Warning: No secondary_lora configured for WAN action '{action}'")
        
        return (primary_lora, secondary_lora, True)


class ChromaActionSelectNode:
    """
    Action selector for Chroma workflows.
    Outputs a single configured LoRA name per action.
    """
    
    SECTION_NAME = "chroma_actions"
    PLACEHOLDER = "PLEASE SELECT A CHROMA ACTION"
    
    @classmethod
    def INPUT_TYPES(cls):
        action_list = get_action_list(cls.SECTION_NAME, cls.PLACEHOLDER)
        return {
            "required": {
                "action": (action_list, {
                    "default": action_list[0] if action_list else cls.PLACEHOLDER
                })
            }
        }
    
    RETURN_TYPES = ("STRING", "BOOLEAN")
    RETURN_NAMES = ("lora_name", "has_selection")
    FUNCTION = "process"
    CATEGORY = "EasyFilePaths"
    DESCRIPTION = "Select a Chroma action and output the pre-configured lora name."
    
    def process(self, action):
        if action in (self.PLACEHOLDER, "none"):
            raise ValueError("Please select a Chroma action from the dropdown. The node has not been configured.")
        
        action_loras = load_action_section(self.SECTION_NAME)
        if action not in action_loras:
            raise ValueError(
                f"Action '{action}' is not configured in section '{self.SECTION_NAME}' of {resolve_action_config_path()}. "
                "Please add a lora mapping for this action."
            )
        
        lora_name = action_loras[action]
        if not lora_name:
            print(f"Warning: No lora configured for Chroma action '{action}'")
        
        return (lora_name, True)


class QwenActionSelectNode:
    """
    Action selector for QWEN workflows.
    Outputs a single configured LoRA name per action.
    """
    
    SECTION_NAME = "qwen_actions"
    PLACEHOLDER = "PLEASE SELECT A QWEN ACTION"
    
    @classmethod
    def INPUT_TYPES(cls):
        action_list = get_action_list(cls.SECTION_NAME, cls.PLACEHOLDER)
        return {
            "required": {
                "action": (action_list, {
                    "default": action_list[0] if action_list else cls.PLACEHOLDER
                })
            }
        }
    
    RETURN_TYPES = ("STRING", "BOOLEAN")
    RETURN_NAMES = ("lora_name", "has_selection")
    FUNCTION = "process"
    CATEGORY = "EasyFilePaths"
    DESCRIPTION = "Select a QWEN action and output the pre-configured lora name."
    
    def process(self, action):
        if action in (self.PLACEHOLDER, "none"):
            raise ValueError("Please select a QWEN action from the dropdown. The node has not been configured.")
        
        action_loras = load_action_section(self.SECTION_NAME)
        if action not in action_loras:
            raise ValueError(
                f"Action '{action}' is not configured in section '{self.SECTION_NAME}' of {resolve_action_config_path()}. "
                "Please add a lora mapping for this action."
            )
        
        lora_name = action_loras[action]
        if not lora_name:
            print(f"Warning: No lora configured for QWEN action '{action}'")
        
        return (lora_name, True)


# Export the node registration
NODE_CLASS_MAPPINGS = {
    "WanActionSelect": WanActionSelectNode,
    "ChromaActionSelect": ChromaActionSelectNode,
    "QwenActionSelect": QwenActionSelectNode,
}

# Export the node display names
NODE_DISPLAY_NAME_MAPPINGS = {
    "WanActionSelect": "WAN Action Select",
    "ChromaActionSelect": "Chroma Action Select",
    "QwenActionSelect": "QWEN Action Select",
}

