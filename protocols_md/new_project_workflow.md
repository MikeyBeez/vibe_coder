---
protocol_name: new_project_workflow
description: A step-by-step workflow for creating a new, git-initialized project, setting it as active, and creating a remote GitHub repository.
version: "1.0"
---

# New Project Workflow

This protocol guides the agent through the process of creating a new project, initializing a Git repository, creating a remote GitHub repository, and setting the new project as the active project.

```json
{
  "protocol_name": "new_project_workflow",
  "version": "1.0",
  "description": "A step-by-step workflow for creating a new, git-initialized project, setting it as active, and creating a remote GitHub repository.",
  "steps": [
    {
      "step_id": "get_project_name",
      "name": "Get Project Name",
      "description": "Prompt the user for the desired project name.",
      "type": "interaction",
      "prompt": "Please enter the name for the new project (e.g., 'my-awesome-app'):"
    },
    {
      "step_id": "create_directory",
      "name": "Create Project Directory",
      "description": "Create the main directory for the new project in the workspace.",
      "type": "tool_call",
      "tool_name": "create_project_directory",
      "arguments": {
        "project_name": "{get_project_name.user_input}"
      },
      "outputs": {
        "project_path": "{tool_result.project_path}"
      }
    },
    {
      "step_id": "initialize_git",
      "name": "Initialize Git Repository",
      "description": "Initialize a new git repository within the project directory.",
      "type": "tool_call",
      "tool_name": "initialize_git_repository",
      "arguments": {
        "project_path": "{create_directory.project_path}"
      }
    },
    {
      "step_id": "create_remote",
      "name": "Create GitHub Repository",
      "description": "Create a remote repository on GitHub and link it to the local project.",
      "type": "tool_call",
      "tool_name": "create_github_repository",
      "arguments": {
        "project_path": "{create_directory.project_path}",
        "project_name": "{get_project_name.user_input}"
      },
      "outputs": {
        "repo_url": "{tool_result.repo_url}"
      }
    },
    {
      "step_id": "set_active",
      "name": "Set Active Project",
      "description": "Set the newly created project as the active project for the session.",
      "type": "tool_call",
      "tool_name": "set_active_project",
      "arguments": {
        "project_path": "{create_directory.project_path}"
      }
    },
    {
      "step_id": "confirm_success",
      "name": "Confirm Success",
      "description": "Inform the user that the project has been successfully created and provide relevant links.",
      "type": "response",
      "message": "✅ Project '{get_project_name.user_input}' created successfully!\n\nLocal Path: {create_directory.project_path}\nRemote URL: {create_remote.repo_url}\n\nThis is now the active project."
    }
  ]
}
```