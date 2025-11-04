import os
import json
from typing import List


def load_action_config():
    """Load action configuration from action_config.json"""
    config_path = os.path.join(os.path.dirname(__file__), "action_config.json")
    action_loras = {}
    
    if os.path.exists(config_path):
        try:
            with open(config_path, 'r') as f:
                config = json.load(f)
                action_loras = config.get("action_loras", {})
        except Exception as e:
            print(f"Error loading action config: {e}")
    else:
        print("Action config file not found. Using defaults.")
    
    return action_loras


def get_action_list():
    """Get the list of action names for the dropdown"""
    # Reload config on each call (supports hot reload)
    action_loras = load_action_config()
    
    # Get sorted list of action names
    action_list = sorted(list(action_loras.keys()))
    
    # Add a default "none" option if no actions found
    if not action_list:
        action_list = ["none"]
    
    # Add placeholder at the beginning to require user selection
    placeholder = "PLEASE SELECT AN ACTION"
    if action_list and action_list[0] != placeholder:
        action_list.insert(0, placeholder)
    
    return action_list


class ActionLoraSelectNode:
    """
    A custom node that provides a dropdown of actions and outputs
    the pre-configured lora file name for the selected action.
    """
    
    @classmethod
    def INPUT_TYPES(cls):
        """Define the input types for the node"""
        action_list = get_action_list()
        
        return {
            "required": {
                "action": (action_list, {
                    "default": action_list[0] if action_list else "PLEASE SELECT AN ACTION"
                })
            }
        }
    
    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("lora_name",)
    FUNCTION = "process"
    CATEGORY = "EasyFilePaths"
    DESCRIPTION = "Select an action and automatically load the pre-configured lora file name"
    
    def process(self, action):
        """Process the selected action and return configured lora name"""
        # Check if user hasn't configured the node
        if action == "PLEASE SELECT AN ACTION" or action == "none":
            raise ValueError("Please select an action from the dropdown. The node has not been configured.")
        
        # Load the action lora mappings
        action_loras = load_action_config()
        
        # Check if the selected action has lora configuration
        if action not in action_loras:
            raise ValueError(f"Action '{action}' is not configured in action_config.json. "
                           f"Please add a lora mapping for this action.")
        
        # Get the lora name for this action
        lora_name = action_loras[action]
        
        # Validate that lora is configured
        if not lora_name:
            print(f"Warning: No lora configured for action '{action}'")
        
        return (lora_name,)


# Export the node registration
NODE_CLASS_MAPPINGS = {
    "ActionLoraSelect": ActionLoraSelectNode
}

# Export the node display names
NODE_DISPLAY_NAME_MAPPINGS = {
    "ActionLoraSelect": "Action Lora Select"
}

