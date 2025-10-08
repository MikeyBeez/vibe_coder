# ~/vibe_coder/app/tools.py

import os
from typing import Dict, Any

def list_project_files(path: str = ".") -> Dict[str, Any]:
    """
    Lists files and directories within the project's root folder.
    This tool is sandboxed to the project directory and cannot access parent directories.

    Args:
        path (str): A relative path within the project. Defaults to the root (".").

    Returns:
        A dictionary containing the result or an error message.
    """
    project_root = os.path.abspath(".")
    target_path = os.path.abspath(os.path.join(project_root, path))

    # Security check: Ensure the target path is within the project root.
    if not target_path.startswith(project_root):
        return {
            "error": "Access denied. Path is outside the project directory."
        }

    try:
        if not os.path.isdir(target_path):
            return {
                "error": f"Path '{path}' is not a valid directory."
            }
        
        items = os.listdir(target_path)
        return {
            "path": path,
            "contents": items
        }
    except Exception as e:
        return {
            "error": f"An unexpected error occurred: {e}"
        }

def read_and_archive_task(filepath: str = "/tmp/vibe_coder_task.txt") -> Dict[str, Any]:
    """
    Reads the content of a specified task file and then renames it by appending '.old'.
    This prevents the same task from being read multiple times.

    Args:
        filepath (str): The absolute path to the task file. Defaults to '/tmp/vibe_coder_task.txt'.

    Returns:
        A dictionary containing the file's content or an error message.
    """
    try:
        with open(filepath, "r") as f:
            content = f.read()
        
        # Archive the file by renaming it
        archive_path = f"{filepath}.old"
        os.rename(filepath, archive_path)
        
        return {
            "success": True,
            "content": content,
            "archived_to": archive_path
        }
    except FileNotFoundError:
        return {
            "error": f"Task file not found at '{filepath}'. Please create it first."
        }
    except Exception as e:
        return {
            "error": f"An unexpected error occurred while reading or archiving the file: {e}"
        }


# --- Tool Registry ---
# This dictionary acts as a simple registry for our tools.
AVAILABLE_TOOLS = {
    "list_project_files": list_project_files,
    "read_and_archive_task": read_and_archive_task,
}

# --- Tool Descriptions for the LLM ---
# This is the text that will be inserted into the system prompt.
TOOL_DESCRIPTIONS = """
You have access to the following tools. To use a tool, you must respond with a JSON object with a single key "tool_call".
The value should be another JSON object with "name" and "arguments" keys.
Do not add any other text outside of this JSON object.

Example:
{
    "tool_call": {
        "name": "list_project_files",
        "arguments": {
            "path": "app"
        }
    }
}

Here are the available tools:
- `list_project_files(path: str = ".")`: Lists files and directories within the project's root folder. The 'path' argument must be a relative path from the project root.
- `read_and_archive_task(filepath: str = "/tmp/vibe_coder_task.txt")`: Reads a task file from a temporary location and archives it by renaming it to '.old'. This is used to inject external tasks into the conversation.
"""


