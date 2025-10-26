---
protocol_name: run_linter_formatter_protocol
---

# Run Linter/Formatter Protocol

This protocol guides the agent on how to use the `run_linter_formatter` tool to execute linting or formatting commands within an active project.

```json
{
  "protocol_name": "run_linter_formatter_protocol",
  "description": "Executes a specified linter or formatter command within the active project.",
  "steps": [
    {
      "step_id": "1",
      "name": "Get Linter/Formatter Command",
      "type": "interaction",
      "prompt": "Please provide the linter or formatter command to run (e.g., 'ruff check .', 'black .'):"
    },
    {
      "step_id": "2",
      "name": "Get Target Path (Optional)",
      "type": "interaction",
      "prompt": "(Optional) Provide a relative path within the active project to run the command (e.g., 'src/app'). Leave blank for the project root:",
      "optional": true
    },
    {
      "step_id": "3",
      "name": "Execute Linter/Formatter",
      "type": "tool_call",
      "tool_name": "run_linter_formatter",
      "arguments": {
        "command": "{1.user_input}",
        "path": "{2.user_input}"
      },
      "outputs": {
        "stdout": "stdout",
        "stderr": "stderr",
        "error": "error"
      }
    },
    {
      "step_id": "4",
      "name": "Report Results",
      "type": "response",
      "message": "Linter/Formatter Execution Results:\n\nStdout:\n```\n{3.stdout}\n```\n\nStderr:\n```\n{3.stderr}\n```\n\nError:\n```\n{3.error}\n```"
    }
  ]
}
```
```