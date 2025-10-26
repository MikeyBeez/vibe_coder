import os
from typing import Dict, Any
from ..project_manager import ProjectManager

project_manager = ProjectManager()

WORKSPACE_DIR = os.path.abspath("workspace")

def create_project_directory(project_name: str) -> Dict[str, Any]:
    """
    Creates a new project directory inside the workspace and adds it to the project database.

    Args:
        project_name (str): The name for the new project directory.

    Returns:
        A dictionary containing the absolute path of the new directory or an error.
    """
    if not os.path.exists(WORKSPACE_DIR):
        os.makedirs(WORKSPACE_DIR)

    project_path = os.path.join(WORKSPACE_DIR, project_name)

    if os.path.exists(project_path):
        return {"error": f"Project directory '{project_name}' already exists."}

    try:
        os.makedirs(project_path)
        # Add to project database
        add_result = project_manager.add_project(project_name, project_path, f"Project created via newproject workflow.")
        if add_result.get("error"):
            # If adding to DB fails, try to clean up the created directory
            os.rmdir(project_path)
            return {"error": f"Failed to add project to database: {add_result.get('error')}"}

        return {"success": True, "project_path": project_path}
    except Exception as e:
        return {"error": f"Failed to create directory or add to database: {e}"}
