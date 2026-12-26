import argparse
import os
import sys

from dotenv import load_dotenv
from openai import OpenAI
from openai.types.chat.chat_completion import ChatCompletion
from openai.types.chat.chat_completion_message_param import ChatCompletionMessageParam

from call_function import AVAILABLE_TOOLS, call_function

MAX_ITERATIONS = 20
DEFAULT_MODEL = "openrouter/free"


SYSTEM_PROMPT = """
You are a helpful AI coding agent.

When a user asks a question or makes a request, make a plan using the available tools. You can perform the following operations:

- List files and directories
- Read file contents
- Execute Python files with optional arguments
- Write or overwrite files

All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.
"""

parser = argparse.ArgumentParser(description="AI Coding Agent")
parser.add_argument("user_prompt", type=str, help="User prompt")
parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
parser.add_argument(
    "--model",
    type=str,
    default=DEFAULT_MODEL,
    help=f"OpenRouter model to use (default: {DEFAULT_MODEL})",
)
args = parser.parse_args()

load_dotenv()
api_key = os.environ.get("OPENROUTER_API_KEY")

if api_key == None:
    raise RuntimeError("OPENROUTER_API_KEY is None!")

def main():
    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key
    )

    messages: list[ChatCompletionMessageParam] = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": args.user_prompt},
    ]

    for iteration in range(1, MAX_ITERATIONS + 1):
        response = generate_content(client, messages, args.model)

        if args.verbose:
            print_usage(response, iteration)

        if not response.choices:
            print("Error: OpenRouter returned no choices.")
            sys.exit(1)

        assistant_message = response.choices[0].message

        if not assistant_message.tool_calls:
            print(f"Final response:\n{assistant_message.content}")
            return

        messages.append(assistant_message.model_dump(exclude_none=True))  # type: ignore[arg-type]

        for tool_call in assistant_message.tool_calls:
            if tool_call.type != "function":
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": f"Error: Unsupported tool call type: {tool_call.type}",
                    }
                )
                continue
            tool_result = call_function(tool_call, verbose=args.verbose)
            messages.append(tool_result)
            if args.verbose:
                print(f"-> {tool_result['content']}")

    print(
        f"Error: Maximum iterations ({MAX_ITERATIONS}) reached without a final response."
    )
    sys.exit(1)


def generate_content(
    client: OpenAI,
    messages: list[ChatCompletionMessageParam],
    model: str = DEFAULT_MODEL,
) -> ChatCompletion:
    return client.chat.completions.create(
        model=model,
        messages=messages,
        tools=AVAILABLE_TOOLS,
    )


def print_usage(response: ChatCompletion, iteration: int) -> None:
    if response.usage is None:
        raise RuntimeError("OpenRouter response usage is None!")

    if iteration == 1:
        print(f"User Prompt: {args.user_prompt}")
    print(f"[Iteration {iteration}] Prompt Tokens: {response.usage.prompt_tokens}")
    print(f"[Iteration {iteration}] Response Tokens: {response.usage.completion_tokens}")


if __name__ == "__main__":
    main()
