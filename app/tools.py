import os
import subprocess
from typing import Dict, Any
from .project_manager import ProjectManager
from .tools_library.create_project_directory import create_project_directory
from .tools_library.initialize_git_repository import initialize_git_repository
from .tools_library.create_github_repository import create_github_repository
from .tools_library.set_active_project import set_active_project
from .tools_library.list_project_files import list_project_files
from .tools_library.read_and_archive_task import read_and_archive_task
from .tools_library.list_projects import list_projects
from .tools_library.run_linter_formatter import run_linter_formatter
from .tools_library.search_project_files import search_project_files

# --- Constants ---
WORKSPACE_DIR = os.path.abspath("workspace")

# Initialize ProjectManager (assuming it uses vibe_coder.db)
project_manager = ProjectManager()

# --- Tool Functions ---












def delete_project_file(file_path: str) -> Dict[str, Any]:
    """
    Deletes a specified file or empty directory within the currently active project's root folder.
    This tool is sandboxed to the active project directory and cannot access parent directories.

    Args:
        file_path (str): A relative path to the file or directory within the active project to delete.

    Returns:
        A dictionary indicating success or an error message.
    """
    active_project = project_manager.get_active_project()
    if not active_project:
        return {"error": "No active project set. Please use /selectproject first."}

    project_root = active_project["project_path"]
    target_path = os.path.abspath(os.path.join(project_root, file_path))

    # Security check: Ensure the target path is within the project root.
    if not target_path.startswith(project_root):
        return {"error": "Access denied. Path is outside the active project directory."}

    try:
        if os.path.isfile(target_path):
            os.remove(target_path)
            return {"success": True, "message": f"File '{file_path}' deleted successfully."}
        elif os.path.isdir(target_path):
            # Only allow deleting empty directories for safety
            if not os.listdir(target_path):
                os.rmdir(target_path)
                return {"success": True, "message": f"Empty directory '{file_path}' deleted successfully."}
            else:
                return {"error": f"Directory '{file_path}' is not empty. Only empty directories can be deleted."}
        else:
            return {"error": f"Path '{file_path}' does not exist or is not a file/directory."}
    except Exception as e:
        return {"error": f"An unexpected error occurred: {e}"}


def write_project_file(file_path: str, content: str) -> Dict[str, Any]:
    """
    Writes content to a specified file within the currently active project's root folder.
    This tool is sandboxed to the active project directory and cannot access parent directories.
    If the file does not exist, it will be created. If it exists, its content will be overwritten.

    Args:
        file_path (str): A relative path to the file within the active project.
        content (str): The content to write to the file.

    Returns:
        A dictionary indicating success or an error message.
    """
    active_project = project_manager.get_active_project()
    if not active_project:
        return {"error": "No active project set. Please use /selectproject first."}

    project_root = active_project["project_path"]
    target_path = os.path.abspath(os.path.join(project_root, file_path))

    # Security check: Ensure the target path is within the project root.
    if not target_path.startswith(project_root):
        return {"error": "Access denied. Path is outside the active project directory."}

    try:
        # Ensure the directory exists before writing the file
        os.makedirs(os.path.dirname(target_path), exist_ok=True)
        with open(target_path, "w") as f:
            f.write(content)
        return {"success": True, "message": f"File '{file_path}' written successfully."}
    except Exception as e:
        return {"error": f"An unexpected error occurred: {e}"}


def read_project_file(file_path: str) -> Dict[str, Any]:
    """
    Reads the content of a specified file within the currently active project's root folder.
    This tool is sandboxed to the active project directory and cannot access parent directories.

    Args:
        file_path (str): A relative path to the file within the active project.

    Returns:
        A dictionary containing the file's content or an error message.
    """
    active_project = project_manager.get_active_project()
    if not active_project:
        return {"error": "No active project set. Please use /selectproject first."}

    project_root = active_project["project_path"]

    target_path = os.path.abspath(os.path.join(project_root, file_path))

    # Security check: Ensure the target path is within the project root.

    if not target_path.startswith(project_root):

        return {

            "error": "Access denied. Path is outside the active project directory."

        }

    try:

        if not os.path.isfile(target_path):

            return {

                "error": f"Path '{file_path}' is not a valid file."

            }

        with open(target_path, "r") as f:

            content = f.read()

        return {"success": True, "content": content}

    except Exception as e:

        return {"error": f"An unexpected error occurred: {e}"}


# --- Tool Registry ---
# This dictionary acts as a simple registry for our tools.
AVAILABLE_TOOLS = {
    "list_project_files": list_project_files,
    "read_and_archive_task": read_and_archive_task,
    "create_project_directory": create_project_directory,
    "initialize_git_repository": initialize_git_repository,
    "create_github_repository": create_github_repository,
    "set_active_project": set_active_project,
    "list_projects": list_projects,
    "run_linter_formatter": run_linter_formatter,
    "read_project_file": read_project_file,
    "write_project_file": write_project_file,
    "delete_project_file": delete_project_file,
    "search_project_files": search_project_files,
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
- `list_project_files(path: str = ".")`: Lists files and directories within the currently active project's root folder. The 'path' argument must be a relative path from the active project root. Requires an active project to be set.
- `read_and_archive_task(filepath: str = "/tmp/vibe_coder_task.txt")`: Reads a task file from a temporary location and archives it by renaming it to '.old'. This is used to inject external tasks into the conversation.
- `create_project_directory(project_name: str)`: Creates a new project directory inside the 'workspace/' and adds it to the project database.
- `initialize_git_repository(project_path: str)`: Initializes a new Git repository in the specified directory, adds a README, and makes an initial commit. 'project_path' must be an absolute path.
- `create_github_repository(project_path: str, project_name: str)`: Creates a public GitHub repository and links it to the local project. Requires the GitHub CLI ('gh') to be installed and authenticated. 'project_path' must be an absolute path.
- `set_active_project(project_name: str)`: Sets the specified project as the active project in the database. The project must already exist in the database.
- `list_projects()`: Lists the names of all projects currently managed in the database.
- `run_linter_formatter(command: str, path: str = ".")`: Executes a specified linter or formatter command (e.g., "ruff check .", "black .") within a given directory. 'path' must be a relative path from the active project root. Requires an active project to be set.
- `read_project_file(file_path: str)`: Reads the content of a specified file within the currently active project's root folder. The 'file_path' argument must be a relative path from the active project root. Requires an active project to be set.
- `write_project_file(file_path: str, content: str)`: Writes content to a specified file within the currently active project's root folder. The 'file_path' argument must be a relative path from the active project root. If the file does not exist, it will be created. If it exists, its content will be overwritten. Requires an active project to be set.
- `delete_project_file(file_path: str)`: Deletes a specified file or empty directory within the currently active project's root folder. The 'file_path' argument must be a relative path from the active project root. Requires an active project to be set.
- `search_project_files(pattern: str, path: str = ".")`: Searches for a regular expression pattern within the content of files in the currently active project's root folder. The 'pattern' argument is the regex to search for, and 'path' is a relative path to start the search from. Requires an active project to be set.
"""
