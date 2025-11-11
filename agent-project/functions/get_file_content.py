import os
from google.genai import types
from .config import MAX_FILE_CHARS

def get_file_content(working_directory, file_path):
    try:
        # Create the full path
        full_path = os.path.join(working_directory, file_path)
        
        # Normalize both paths to resolve any .. or . references
        normalized_full_path = os.path.normpath(os.path.abspath(full_path))
        normalized_working_dir = os.path.normpath(os.path.abspath(working_directory))
        
        # Check if the full path is within the working directory
        if not normalized_full_path.startswith(normalized_working_dir):
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
        
        # Check if it exists and is a file
        if not os.path.exists(normalized_full_path) or not os.path.isfile(normalized_full_path):
            return f'Error: File not found or is not a regular file: "{file_path}"'
        
        # Read file content
        with open(normalized_full_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Truncate if necessary
        if len(content) > MAX_FILE_CHARS:
            content = content[:MAX_FILE_CHARS]
            content += f'[...File "{file_path}" truncated at {MAX_FILE_CHARS} characters]'
        
        return content
    
    except Exception as e:
        return f"Error: {str(e)}"
    
schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Reads and returns the contents of a file, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to the file to read, relative to the working directory.",
            ),
        },
        required=["file_path"],
    ),
)