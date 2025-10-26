---
protocol_name: add_new_tool_protocol
---

# Add New Tool Protocol

This protocol guides the agent through the process of adding a new tool to the Vibe Coder system.

```json
{
  "protocol_name": "add_new_tool_protocol",
  "description": "A protocol for adding new tools to the Vibe Coder system.",
  "steps": [
    {
      "step_id": "1",
      "name": "Get Tool Name",
      "type": "interaction",
      "prompt": "Please provide the name of the new tool (e.g., 'my_new_tool'):"
    },
    {
      "step_id": "2",
      "name": "Get Tool Arguments (Python signature format)",
      "type": "interaction",
      "prompt": "Please provide the arguments for the new tool in Python function signature format (e.g., 'arg1: str, arg2: int = 0'):"
    },
    {
      "step_id": "3",
      "name": "Get Tool Description",
      "type": "interaction",
      "prompt": "Please provide a concise description for the new tool:",
      "multiline": true
    },
    {
      "step_id": "4",
      "name": "Get Tool Implementation (Python code)",
      "type": "interaction",
      "prompt": "Please provide the Python code for the new tool function. Ensure it returns a Dict[str, Any] and handles errors appropriately:",
      "multiline": true,
      "code_block": true,
      "language": "python"
    },
    {
      "step_id": "5",
      "name": "Add Tool to app/tools.py",
      "type": "tool_code",
      "tool_name": "replace",
      "arguments": {
        "file_path": "/home/bee/vibe_coder/app/tools.py",
        "instruction": "Add the new tool function, update AVAILABLE_TOOLS, and update TOOL_DESCRIPTIONS.",
        "old_string": "# --- Tool Registry ---\n# This dictionary acts as a simple registry for our tools.\nAVAILABLE_TOOLS = {",
        "new_string": "{4.user_input}\n\n# --- Tool Registry ---\n# This dictionary acts as a simple registry for our tools.\nAVAILABLE_TOOLS = {\n    \"{1.user_input}\": {1.user_input},"
      },
      "outputs": {
        "success": "success",
        "error": "error"
      }
    },
    {
      "step_id": "6",
      "name": "Update TOOL_DESCRIPTIONS",
      "type": "tool_code",
      "tool_name": "replace",
      "arguments": {
        "file_path": "/home/bee/vibe_coder/app/tools.py",
        "instruction": "Add the new tool's description to TOOL_DESCRIPTIONS.",
        "old_string": "- `run_linter_formatter(command: str, path: str = ".")`: Executes a specified linter or formatter command (e.g., \"ruff check .\", \"black .\") within a given directory. 'path' must be a relative path from the active project root. Requires an active project to be set.\n""",
        "new_string": "- `run_linter_formatter(command: str, path: str = ".")`: Executes a specified linter or formatter command (e.g., \"ruff check .\", \"black .\") within a given directory. 'path' must be a relative path from the active project root. Requires an active project to be set.\n- `{1.user_input}({2.user_input})`: {3.user_input}\n"""
      },
      "outputs": {
        "success": "success",
        "error": "error"
      }
    },
    {
      "step_id": "7",
      "name": "Sync Protocols",
      "type": "tool_code",
      "tool_name": "run_shell_command",
      "arguments": {
        "command": "/home/bee/vibe_coder/.venv/bin/python -c \"from app.protocol_manager import ProtocolManager; pm = ProtocolManager(); pm.sync_from_markdown_directory()\"",
        "description": "Sync new protocol from markdown directory to the database."
      },
      "outputs": {
        "stdout": "stdout",
        "stderr": "stderr",
        "error": "error"
      }
    },
    {
      "step_id": "8",
      "name": "Report Tool Addition Status",
      "type": "response",
      "message": "Tool addition process completed. Sync output:\nStdout: {7.stdout}\nStderr: {7.stderr}\nError: {7.error}"
    }
  ]
}
```