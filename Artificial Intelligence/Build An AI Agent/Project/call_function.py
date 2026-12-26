import json
from typing import Any, Callable

from openai.types.chat.chat_completion_message_tool_call import (
    ChatCompletionMessageToolCall,
)
from openai.types.chat.chat_completion_tool_message_param import (
    ChatCompletionToolMessageParam,
)
from openai.types.chat.chat_completion_tool_param import ChatCompletionToolParam

from functions.get_file_content import get_file_content
from functions.get_files_info import get_files_info
from functions.run_python_file import run_python_file
from functions.write_file import write_file

WORKING_DIR = "./calculator"

FUNCTION_MAP: dict[str, Callable[..., str]] = {
    "get_files_info": get_files_info,
    "get_file_content": get_file_content,
    "write_file": write_file,
    "run_python_file": run_python_file,
}

AVAILABLE_TOOLS: list[ChatCompletionToolParam] = [
    {
        "type": "function",
        "function": {
            "name": "get_files_info",
            "description": "Lists files in the specified directory along with their sizes, constrained to the working directory.",
            "parameters": {
                "type": "object",
                "properties": {
                    "directory": {
                        "type": "string",
                        "description": "The directory to list files from, relative to the working directory. If not provided, lists files in the working directory itself.",
                    }
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_file_content",
            "description": "Reads and returns the contents of a file within the working directory (truncated at 10,000 characters).",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": "The path to the file to read, relative to the working directory.",
                    }
                },
                "required": ["file_path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "Writes or overwrites a file within the working directory, creating parent directories if needed.",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": "The path to the file to write, relative to the working directory.",
                    },
                    "content": {
                        "type": "string",
                        "description": "The content to write into the file.",
                    },
                },
                "required": ["file_path", "content"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "run_python_file",
            "description": "Executes a Python file within the working directory with optional command-line arguments.",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": "The path to the Python file to execute, relative to the working directory.",
                    },
                    "args": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Optional list of command-line arguments to pass to the Python script.",
                    },
                },
                "required": ["file_path"],
            },
        },
    },
]


def call_function(
    tool_call: ChatCompletionMessageToolCall,
    verbose: bool = False,
) -> ChatCompletionToolMessageParam:
    function_name = tool_call.function.name
    raw_args = tool_call.function.arguments or "{}"

    if verbose:
        print(f"Calling function: {function_name}({raw_args})")
    else:
        print(f" - Calling function: {function_name}")

    func = FUNCTION_MAP.get(function_name)
    if func is None:
        return {
            "role": "tool",
            "tool_call_id": tool_call.id,
            "content": f"Error: Unknown function: {function_name}",
        }

    try:
        args: Any = json.loads(raw_args)
    except json.JSONDecodeError as e:
        return {
            "role": "tool",
            "tool_call_id": tool_call.id,
            "content": f"Error: Invalid JSON arguments for {function_name}: {e}",
        }

    if not isinstance(args, dict):
        return {
            "role": "tool",
            "tool_call_id": tool_call.id,
            "content": f"Error: Arguments for {function_name} must be a JSON object",
        }

    args["working_directory"] = WORKING_DIR
    try:
        result = func(**args)
    except TypeError as e:
        result = f"Error: Invalid arguments for {function_name}: {e}"

    return {
        "role": "tool",
        "tool_call_id": tool_call.id,
        "content": result,
    }
