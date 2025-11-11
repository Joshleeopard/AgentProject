import os
import subprocess
from google.genai import types

def run_python_file(working_directory, file_path, args=None):  # Change to None instead of []
    if args is None:
        args = []
        
    try:
        # Create the full path
        full_path = os.path.join(working_directory, file_path)
        
        # Normalize both paths to resolve any .. or . references
        normalized_full_path = os.path.normpath(os.path.abspath(full_path))
        normalized_working_dir = os.path.normpath(os.path.abspath(working_directory))
        
        # Check if the full path is within the working directory
        if not normalized_full_path.startswith(normalized_working_dir):
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        
        # Check if file exists
        if not os.path.exists(normalized_full_path):
            return f'Error: File "{file_path}" not found.'
        
        # Check if file ends with .py
        if not file_path.endswith('.py'):
            return f'Error: "{file_path}" is not a Python file.'
        
        # Run the Python file
        result = subprocess.run(
            ['python', normalized_full_path] + args,
            cwd=normalized_working_dir,
            capture_output=True,
            text=True,
            timeout=30
        )
        
        # Format output
        output_parts = []
        
        if result.stdout:
            output_parts.append(f"STDOUT:\n{result.stdout}")
        
        if result.stderr:
            output_parts.append(f"STDERR:\n{result.stderr}")
        
        if result.returncode != 0:
            output_parts.append(f"Process exited with code {result.returncode}")
        
        if not output_parts:
            return "No output produced."
        
        return "\n".join(output_parts)
    
    except subprocess.TimeoutExpired:
        return "Error: executing Python file: Process timed out after 30 seconds"
    except Exception as e:
        return f"Error: executing Python file: {e}"

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a Python file with optional command-line arguments, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to the Python file to execute, relative to the working directory.",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="Optional command-line arguments to pass to the Python file.",
                items=types.Schema(type=types.Type.STRING),
            ),
        },
        required=["file_path"],
    ),
)