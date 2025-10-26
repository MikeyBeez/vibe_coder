from typing import Dict, Any
from ..project_manager import ProjectManager

project_manager = ProjectManager()

def set_active_project(project_name: str) -> Dict[str, Any]:
    """
    Sets the active project in the database.

    Args:
        project_name (str): The name of the project to set as active.

    Returns:
        A dictionary indicating success or failure.
    """
    set_result = project_manager.set_active_project(project_name)
    if set_result.get("success"):
        return {"success": True, "message": f"Project '{project_name}' set as active."}
    else:
        return {"error": set_result.get("error")}
