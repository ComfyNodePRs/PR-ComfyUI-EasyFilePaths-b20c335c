class LineCounterNode:
    """
    A node that counts the number of lines in a multiline string.
    Input: multiline string
    Output: integer (line count)
    """
    
    @classmethod
    def INPUT_TYPES(cls):
        """
        Define the input types for the node.
        Returns the input schema with multiline string input.
        """
        return {
            "required": {
                "multiline_string": ("STRING", {
                    "multiline": True,
                    "default": ""
                })
            }
        }
    
    RETURN_TYPES = ("INT",)
    RETURN_NAMES = ("line_count",)
    FUNCTION = "process"
    CATEGORY = "utility"
    DESCRIPTION = "Count the number of lines in a multiline string"
    
    def process(self, multiline_string):
        """Process the multiline string and count lines"""
        # Handle empty string
        if not multiline_string:
            return (0,)
        
        # Split by newlines and count
        # This handles both Unix (\n) and Windows (\r\n) line endings
        lines = multiline_string.splitlines()
        line_count = len(lines)
        
        return (line_count,)

# Export the node registration
NODE_CLASS_MAPPINGS = {
    "LineCounter": LineCounterNode
}

# Export the node display names
NODE_DISPLAY_NAME_MAPPINGS = {
    "LineCounter": "Line Counter"
}

