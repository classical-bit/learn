import os
from openai import OpenAI
from dotenv import load_dotenv
import argparse
from openai.types.chat.chat_completion import ChatCompletion
from openai.types.chat.chat_completion_message_param import ChatCompletionMessageParam


SYSTEM_PROMPT = """
You are a helpful AI coding agent.

When a user asks a question or makes a request, make a plan using the available tools. You can perform the following operations:

- List files and directories
- Read file contents
- Execute Python files with optional arguments
- Write or overwrite files

All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.
"""

parser = argparse.ArgumentParser(description="Chatbot")
parser.add_argument("user_prompt", type=str, help="User prompt")
parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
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

    response = generate_content(client, messages)
    print_response(response)


def generate_content(
    client: OpenAI,
    messages: list[ChatCompletionMessageParam],
) -> ChatCompletion:
    return client.chat.completions.create(
        model="openrouter/free",
        messages=messages,
    )


def print_response(response: ChatCompletion) -> None:
    if response.usage == None:
        raise RuntimeError("OpenRouter response usage is None!")

    if args.verbose:
        print(f"User Prompt: {args.user_prompt}")
        print(f"Prompt Tokens: {response.usage.prompt_tokens}")
        print(f"Response Tokens: {response.usage.completion_tokens}")

    print(f"Response: \n{response.choices[0].message.content}")


if __name__ == "__main__":
    main()
