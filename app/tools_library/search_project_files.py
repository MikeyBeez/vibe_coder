import os
import re
from typing import Dict, Any
from ..project_manager import ProjectManager

project_manager = ProjectManager()

def search_project_files(pattern: str, path: str = ".") -> Dict[str, Any]:
    """
    Searches for a regular expression pattern within the content of files in the currently active project's root folder.
    This tool is sandboxed to the active project directory and cannot access parent directories.

    Args:
        pattern (str): The regular expression (regex) pattern to search for within file contents.
        path (str): A relative path within the active project to start the search from. Defaults to the root (".").

    Returns:
        A dictionary containing a list of matches (file_path, line_number, line_content) or an error message.
    """
    active_project = project_manager.get_active_project()
    if not active_project:
        return {"error": "No active project set. Please use /selectproject first."}

    project_root = active_project["project_path"]
    target_path = os.path.abspath(os.path.join(project_root, path))

    # Security check: Ensure the target path is within the project root.
    if not target_path.startswith(project_root):
        return {"error": "Access denied. Path is outside the active project directory."}

    if not os.path.isdir(target_path):
        return {"error": f"Path '{path}' is not a valid directory."}

    matches = []
    try:
        for root, _, files in os.walk(target_path):
            for file_name in files:
                file_path = os.path.join(root, file_name)
                # Ensure we only read files within the project root (redundant with target_path.startswith, but good for safety)
                if not file_path.startswith(project_root):
                    continue

                try:
                    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                        for line_num, line in enumerate(f, 1):
                            if re.search(pattern, line):
                                matches.append({
                                    "file_path": os.path.relpath(file_path, project_root),
                                    "line_number": line_num,
                                    "line_content": line.strip()
                                })
                except Exception as e:
                    # Log or handle file-specific errors, but don't stop the whole search
                    print(f"Error reading file {file_path}: {e}")
        return {"success": True, "matches": matches}
    except Exception as e:
        return {"error": f"An unexpected error occurred during search: {e}"}
