import os
import json
from .easy_filenamer import load_users

def get_user_list():
    """Get the list of users from users.json, reloading on each call"""
    user_list = load_users()
    
    # Add placeholder at the beginning to require user selection
    placeholder = "PLEASE SELECT A USER"
    if user_list and user_list[0] != placeholder:
        user_list.insert(0, placeholder)
    
    return user_list

class UserSelectNode:
    """
    A simple node that provides a user selection dropdown.
    Outputs just the selected user name.
    """
    
    @classmethod
    def INPUT_TYPES(cls):
        """
        Define the input types for the node.
        Returns the input schema with user dropdown.
        This is called when the node is created or refreshed.
        """
        # Reload user list each time INPUT_TYPES is called
        # This allows the node to refresh without restarting ComfyUI
        user_list = get_user_list()
        
        return {
            "required": {
                "user": (user_list, {
                    "default": user_list[0] if user_list else "PLEASE SELECT A USER"
                })
            }
        }
    
    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("user",)
    FUNCTION = "process"
    CATEGORY = "EasyFilePaths"
    DESCRIPTION = "Output the selected user name"
    
    def process(self, user):
        """Process the selected user and output it"""
        # Check if user hasn't configured the node
        if user == "PLEASE SELECT A USER":
            raise ValueError("Please select a user from the 'user' dropdown. The node has not been configured.")
        
        return (user,)

# Export the node registration
NODE_CLASS_MAPPINGS = {
    "UserSelect": UserSelectNode
}

# Export the node display names
NODE_DISPLAY_NAME_MAPPINGS = {
    "UserSelect": "User Select"
}
