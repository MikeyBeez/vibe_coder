from typing import Dict, Any
from ..project_manager import ProjectManager

project_manager = ProjectManager()

def list_projects() -> Dict[str, Any]:
    """
    Lists all projects in the database.

    Returns:
        A dictionary containing a list of project names or an error.
    """
    projects = project_manager.list_projects()
    project_names = [p["project_name"] for p in projects]
    return {"success": True, "projects": project_names}
