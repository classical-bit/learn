# AI Coding Agent (from Scratch)

A minimal CLI coding agent built in Python using the OpenAI SDK pointed at [OpenRouter](https://openrouter.ai/) — no agent framework required. It takes a coding task from the command line, inspects and edits files inside a sandboxed working directory (`./calculator`), runs Python scripts to verify changes, and loops until it produces a final answer.

## How It Works

1. Sends the system prompt, user prompt, and OpenAI-compatible tool schemas (`AVAILABLE_TOOLS`) to the LLM.
2. If the model returns `tool_calls`, executes each tool via `call_function()` (with `working_directory` injected server-side), appends the assistant message and tool outputs back to `messages`, and repeats.
3. When the model responds without tool calls, prints the final answer and exits.
4. Stops after `MAX_ITERATIONS` (`20`) to prevent infinite loops.

## Project Structure

```text
Project/
├── main.py                  # CLI entry point and agent loop
├── call_function.py         # Tool schemas (AVAILABLE_TOOLS) and dispatcher
├── functions/
│   ├── get_files_info.py    # List files/directories with sizes
│   ├── get_file_content.py  # Read files (truncated at 10,000 chars)
│   ├── write_file.py        # Write/overwrite files (creates parent dirs)
│   └── run_python_file.py   # Execute .py files with timeout and captured output
├── calculator/              # Sample sandboxed target project
│   ├── main.py
│   ├── pkg/
│   │   ├── calculator.py
│   │   └── render.py
│   └── test.py
├── test_get_files_info.py   # Path validation check for get_files_info
├── test_functions.py        # Smoke tests for all four tool functions
├── test_call_function.py    # Tests for tool schema loading and dispatcher errors
├── pyproject.toml
└── uv.lock
```

## Prerequisites

- **Python** `>=3.14` (see `pyproject.toml`)
- **[uv](https://docs.astral.sh/uv/)** package/project manager
- An **OpenRouter API key**

## Setup

1. From this `Project/` directory, install dependencies:

   ```bash
   uv sync
   ```

2. Create a `.env` file in `Project/` with your OpenRouter key:

   ```env
   OPENROUTER_API_KEY=your_openrouter_api_key_here
   ```

   `.env` is gitignored — never commit your API key.

## Usage

```bash
uv run main.py "<your prompt>"
```

### Options

| Flag | Description | Default |
| --- | --- | --- |
| `--verbose` | Print user prompt, per-iteration token usage, full tool arguments, and tool outputs | `False` |
| `--model` | OpenRouter model ID to use | `openrouter/free` |

### Examples

```bash
# Explain the sample project
uv run main.py "explain how the calculator app works"

# Run with verbose logging
uv run main.py "run the calculator tests and report the results" --verbose

# Specify a tool-capable model explicitly
uv run main.py "fix the calculator bug and verify with test.py" --model <provider/model-name>
```

## Available Tools

All paths passed by the model are relative to `WORKING_DIR` (`./calculator`).

| Tool | Purpose | Key Guardrails |
| --- | --- | --- |
| `get_files_info` | Lists sorted entries in a directory with byte size and `is_dir` | Path validation, must be a directory |
| `get_file_content` | Reads a UTF-8 file | Path validation, must be a regular file, truncated at `10,000` chars |
| `write_file` | Writes/overwrites a file (creates parent directories) | Path validation, rejects directories |
| `run_python_file` | Executes a `.py` file with optional args | Path validation, `.py` check, runs with `cwd=./calculator`, `30s` timeout |

## Security & Safety

- **Directory sandboxing:** Every tool checks `os.path.commonpath([working_dir_abs, target]) == working_dir_abs` after normalizing with `os.path.abspath` and `os.path.normpath`.
- **Server-side working directory:** `working_directory` is not exposed in the tool schemas and is injected in `call_function()` after JSON parsing so the model cannot override it.
- **Error-as-string contract:** Tool errors are caught and returned as `Error: ...` strings so the LLM can recover gracefully instead of crashing.
- **Loop & runtime limits:** `MAX_ITERATIONS = 20`, `MAX_CHARS = 10000`, and `timeout = 30` seconds for subprocess execution.

## Running Tests

No API key is required for the local tool and dispatcher tests:

```bash
uv run test_get_files_info.py
uv run test_functions.py
uv run test_call_function.py
uv run calculator/test.py
```

## Troubleshooting

- **`OPENROUTER_API_KEY is None!`** — Make sure `Project/.env` exists and defines `OPENROUTER_API_KEY`.
- **Model ignores tools or returns malformed tool calls** — `openrouter/free` routes to a free model automatically, and not all free models support tool calling reliably. Pass a tool-capable model with `--model <provider/model-name>`.
