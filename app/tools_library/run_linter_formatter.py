import os
import subprocess
from typing import Dict, Any
from ..project_manager import ProjectManager

project_manager = ProjectManager()

def run_linter_formatter(command: str, path: str = ".") -> Dict[str, Any]:
    """
    Executes a specified linter or formatter command within a given directory.

    Args:
        command (str): The shell command to execute (e.g., "ruff check .", "black .").
        path (str): The absolute path to the directory where the command should be run. Defaults to the active project root.

    Returns:
        A dictionary containing the stdout, stderr, or an error message.
    """
    active_project = project_manager.get_active_project()
    if not active_project:
        return {"error": "No active project set. Please use /selectproject first."}

    project_root = active_project["project_path"]
    target_path = os.path.abspath(os.path.join(project_root, path))

    if not target_path.startswith(project_root):
        return {"error": "Access denied. Path is outside the active project directory."}

    if not os.path.isdir(target_path):
        return {"error": f"Path '{path}' is not a valid directory."}

    try:
        result = subprocess.run(command, cwd=target_path, shell=True, capture_output=True, text=True, check=True)
        return {"success": True, "stdout": result.stdout, "stderr": result.stderr}
    except subprocess.CalledProcessError as e:
        return {"error": f"Command failed with exit code {e.returncode}: {e.stderr}"}
    except FileNotFoundError:
        return {"error": f"Command '{command.split()[0]}' not found. Ensure it is installed and in PATH."}
    except Exception as e:
        return {"error": f"An unexpected error occurred: {e}"}
