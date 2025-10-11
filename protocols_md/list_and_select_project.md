---
protocol_name: list_and_select_project
description: Lists available projects and allows the user to select one to set as active.
version: "1.0"
---

# List and Select Project

This protocol guides the user through listing available projects in the workspace and then selecting one to set as the active project.

```json
{
  "protocol_name": "list_and_select_project",
  "version": "1.0",
  "description": "Lists available projects and allows the user to select one to set as active.",
  "steps": [
    {
      "step_id": "list_available_projects",
      "name": "List Available Projects",
      "description": "Use the list_projects tool to get all project names in the workspace.",
      "type": "tool_call",
      "tool_name": "list_projects",
      "arguments": {},
      "outputs": {
        "projects": "{tool_result.projects}"
      }
    },
    {
      "step_id": "display_projects_and_prompt_selection",
      "name": "Display Projects and Prompt Selection",
      "description": "Display the list of projects to the user and ask them to select one.",
      "type": "interaction",
      "prompt": "Available projects: {list_available_projects.projects}\n\nPlease enter the name of the project you want to set as active:"
    },
    {
      "step_id": "set_selected_project_active",
      "name": "Set Selected Project Active",
      "description": "Set the user-selected project as the active project.",
      "type": "tool_call",
      "tool_name": "set_active_project",
      "arguments": {
        "project_name": "{display_projects_and_prompt_selection.user_input}"
      },
      "outputs": {
        "message": "{tool_result.message}"
      }
    },
    {
      "step_id": "confirm_selection",
      "name": "Confirm Selection",
      "description": "Confirm to the user that the project has been set as active.",
      "type": "response",
      "message": "✅ Project '{display_projects_and_prompt_selection.user_input}' is now the active project.\n\n{set_selected_project_active.message}"
    }
  ]
}
```
```