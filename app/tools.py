import os
import subprocess
from typing import Dict, Any
from .project_manager import ProjectManager

# --- Constants ---
WORKSPACE_DIR = os.path.abspath("workspace")

# Initialize ProjectManager (assuming it uses vibe_coder.db)
project_manager = ProjectManager()

# --- Tool Functions ---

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
        return {"error": f"Task file not found at '{filepath}'. Please create it first."}
    except Exception as e:
        return {"error": f"An unexpected error occurred while reading or archiving the file: {e}"}

def list_projects() -> Dict[str, Any]:
    """
    Lists all projects in the database.

    Returns:
        A dictionary containing a list of project names or an error.
    """
    projects = project_manager.list_projects()
    project_names = [p["project_name"] for p in projects]
    return {"success": True, "projects": project_names}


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
"""
