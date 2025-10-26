import os
import subprocess
from typing import Dict, Any

def create_github_repository(project_path: str, project_name: str) -> Dict[str, Any]:
    """
    Creates a new public GitHub repository and links it to the local project.
    Requires the GitHub CLI ('gh') to be installed and authenticated.

    Args:
        project_path (str): The absolute path to the local git repository.
        project_name (str): The desired name for the GitHub repository.

    Returns:
        A dictionary containing the remote URL or an error.
    """
    try:
        result = subprocess.run(
            ["gh", "repo", "create", project_name, "--public", "--source=.", "--remote=origin", "--push"],
            cwd=project_path,
            check=True,
            capture_output=True,
            text=True
        )
        # The URL is the last line of the output
        repo_url = result.stdout.strip().split('\n')[-1]
        return {"success": True, "repo_url": repo_url}
    except FileNotFoundError:
        return {"error": "GitHub CLI ('gh') not found. Please install it and authenticate."}
    except subprocess.CalledProcessError as e:
        return {"error": f"GitHub CLI command failed: {e.stderr}"}
    except Exception as e:
        return {"error": f"An unexpected error occurred: {e}"}
