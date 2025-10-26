import os
from typing import Dict, Any
from ..project_manager import ProjectManager

project_manager = ProjectManager()

def list_project_files(path: str = ".") -> Dict[str, Any]:
    """
    Lists files and directories within the currently active project's root folder.
    This tool is sandboxed to the active project directory and cannot access parent directories.

    Args:
        path (str): A relative path within the active project. Defaults to the root (".").

    Returns:
        A dictionary containing the result or an error message.
    """
    active_project = project_manager.get_active_project()
    if not active_project:
        return {"error": "No active project set. Please use /selectproject first."}

    project_root = active_project["project_path"]
    target_path = os.path.abspath(os.path.join(project_root, path))

    # Security check: Ensure the target path is within the project root.
    if not target_path.startswith(project_root):
        return {
            "error": "Access denied. Path is outside the active project directory."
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
        return {"error": f"An unexpected error occurred: {e}"}
