import os, sys
from dotenv import load_dotenv
from google import genai
from google.genai import types
from functions.get_files_info import schema_get_files_info
from functions.get_file_content import schema_get_file_content
from functions.write_file import schema_write_file
from functions.run_python_file import schema_run_python_file
from call_function import call_function

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")

client = genai.Client(api_key=api_key)

# Updated system prompt
system_prompt = """
You are a helpful AI coding agent.

When a user asks a question or makes a request, make a function call plan. You can perform the following operations:

- List files and directories
- Read file contents
- Execute Python files with optional arguments
- Write or overwrite files

All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.
"""

model_name = "gemini-2.0-flash-001"

# Available functions
available_functions = types.Tool(
    function_declarations=[
        schema_get_files_info,
        schema_get_file_content,
        schema_write_file,
        schema_run_python_file,
    ]
)

def main():
    if len(sys.argv) < 2:
        print("Usage: python main.py '<your prompt>' [--verbose]")
        sys.exit(1)

    verbose = "--verbose" in sys.argv
    args = [arg for arg in sys.argv[1:] if arg != "--verbose"]

    if len(args) < 1:
        print("Usage: python main.py '<your prompt>' [--verbose]")
        sys.exit(1)

    user_prompt = args[0]

    if verbose:
        print(f"User prompt: {user_prompt}")

    messages = [
        types.Content(role="user", parts=[types.Part(text=user_prompt)]),
    ]

    max_iterations = 20
    
    for iteration in range(max_iterations):
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=messages,
                config=types.GenerateContentConfig(
                    tools=[available_functions],
                    system_instruction=system_prompt
                ),
            )

            # Add the response to messages
            for candidate in response.candidates:
                messages.append(candidate.content)

            # Check for function calls FIRST (before checking text)
            has_function_calls = False
            function_responses = []
            
            for candidate in response.candidates:
                for part in candidate.content.parts:
                    if hasattr(part, 'function_call') and part.function_call:
                        has_function_calls = True
                        function_call_result = call_function(part.function_call, verbose=verbose)
                        
                        # Validate the response
                        if not function_call_result.parts or not hasattr(function_call_result.parts[0], 'function_response'):
                            raise Exception("Invalid function call result: missing function_response")
                        
                        # Print the result if verbose
                        if verbose:
                            print(f"-> {function_call_result.parts[0].function_response.response}")
                        
                        function_responses.append(function_call_result)
            
            # Add function responses to messages and continue loop
            if has_function_calls:
                for function_response in function_responses:
                    messages.append(function_response)
                continue  # Continue to next iteration
            
            # Only check for text response if there were no function calls
            if response.text:
                print("Final response:")
                print(response.text)
                
                if verbose:
                    print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
                    print(f"Response tokens: {response.usage_metadata.candidates_token_count}")
                break
            
            # No function calls and no text response - something's wrong
            print("No function calls or text response received")
            break
                
        except Exception as e:
            print(f"Error during generation: {e}")
            break
    else:
        print(f"Reached maximum iterations ({max_iterations})")
    
if __name__ == "__main__":
    main()