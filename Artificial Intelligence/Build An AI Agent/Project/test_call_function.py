from openai.types.chat.chat_completion_message_tool_call import (
    ChatCompletionMessageToolCall,
    Function,
)

from call_function import AVAILABLE_TOOLS, call_function


def make_tool_call(
    call_id: str,
    name: str,
    arguments: str,
) -> ChatCompletionMessageToolCall:
    return ChatCompletionMessageToolCall(
        id=call_id,
        type="function",
        function=Function(name=name, arguments=arguments),
    )


print(f"Loaded {len(AVAILABLE_TOOLS)} tool schemas")
print("\n=== Valid call: get_files_info ===")
print(call_function(make_tool_call("call_1", "get_files_info", '{"directory": "."}'), verbose=True))

print("\n=== Valid call: run_python_file ===")
print(call_function(make_tool_call("call_2", "run_python_file", '{"file_path": "main.py", "args": ["3 + 5"]}')))

print("\n=== Unknown function ===")
print(call_function(make_tool_call("call_3", "delete_everything", "{}")))

print("\n=== Invalid JSON ===")
print(call_function(make_tool_call("call_4", "get_file_content", "{bad json")))

print("\n=== Missing required arg ===")
print(call_function(make_tool_call("call_5", "get_file_content", "{}")))
