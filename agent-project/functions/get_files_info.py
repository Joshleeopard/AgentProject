import os
from google.genai import types

def get_files_info(working_directory, directory="."):  # Add default value
    try:
        # Create the full path
        full_path = os.path.join(working_directory, directory)
        
        # Normalize both paths to resolve any .. or . references
        normalized_full_path = os.path.normpath(os.path.abspath(full_path))
        normalized_working_dir = os.path.normpath(os.path.abspath(working_directory))
        
        # Check if the full path is within the working directory
        if not normalized_full_path.startswith(normalized_working_dir):
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
        
        # Check if directory exists
        if not os.path.exists(normalized_full_path):
            return f'Error: Directory "{directory}" does not exist'
        
        # Check if it's actually a directory
        if not os.path.isdir(normalized_full_path):
            return f'Error: "{directory}" is not a directory'
        
        # Get list of files and directories
        items = os.listdir(normalized_full_path)
        
        # Build the output string
        result = []
        for item in items:
            item_path = os.path.join(normalized_full_path, item)
            file_size = os.path.getsize(item_path)
            is_dir = os.path.isdir(item_path)
            result.append(f"- {item}: file_size={file_size} bytes, is_dir={is_dir}")
        
        return "\n".join(result)
    
    except Exception as e:
        return f"Error: {str(e)}"

# Schema for the function
schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in the specified directory along with their sizes, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="The directory to list files from, relative to the working directory. If not provided, lists files in the working directory itself.",
            ),
        },
        # Remove required parameter since it has a default
    ),
)