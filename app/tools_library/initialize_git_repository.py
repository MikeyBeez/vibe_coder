import os
import subprocess
from typing import Dict, Any

def initialize_git_repository(project_path: str) -> Dict[str, Any]:
    """
    Initializes a new Git repository in the specified directory and makes an initial commit.

    Args:
        project_path (str): The absolute path to the project directory.

    Returns:
        A dictionary indicating success or failure.
    """
    if not os.path.isdir(project_path):
        return {"error": "Project path does not exist or is not a directory."}

    try:
        # git init
        subprocess.run(["git", "init"], cwd=project_path, check=True, capture_output=True)
        
        # Create a README and make an initial commit
        with open(os.path.join(project_path, "README.md"), "w") as f:
            f.write("# New Project\n")
        
        subprocess.run(["git", "add", "README.md"], cwd=project_path, check=True, capture_output=True)
        subprocess.run(["git", "commit", "-m", "Initial commit"], cwd=project_path, check=True, capture_output=True)
        
        return {"success": True, "message": "Git repository initialized and initial commit made."}
    except subprocess.CalledProcessError as e:
        return {"error": f"Git command failed: {e.stderr.decode()}"}
    except Exception as e:
        return {"error": f"An unexpected error occurred: {e}"}

