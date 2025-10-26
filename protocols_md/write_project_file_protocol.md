# Write Project File Protocol

## Purpose
This protocol outlines the steps for using the `write_project_file` tool to write content to a specified file within the active project directory.

## Tool
`write_project_file(file_path: str, content: str)`

## Arguments
- `file_path` (str): A relative path to the file within the active project that you want to write to. If the file does not exist, it will be created. If it exists, its content will be overwritten.
- `content` (str): The content to write to the file.

## Usage Steps
1.  **Ensure Active Project:** Before using this tool, ensure that an active project is set using the `/selectproject` command or by a previous step in a workflow that sets the active project.
2.  **Specify File Path and Content:** Provide the `file_path` argument as a relative path from the active project's root directory to the target file, and the `content` to be written.
3.  **Execute Tool:** Call the `write_project_file` tool with the specified `file_path` and `content`.

## Example

```json
{
    "tool_call": {
        "name": "write_project_file",
        "arguments": {
            "file_path": "src/new_feature.py",
            "content": "def new_function():\n    print(\"New feature implemented!\")\n"
        }
    }
}
```

## Expected Output
-   **Success:** A dictionary containing `"success": True` and a `"message"` indicating the file was written successfully.
    ```json
    {
        "success": True,
        "message": "File 'src/new_feature.py' written successfully."
    }
    ```
-   **Error (No Active Project):** If no active project is set.
    ```json
    {
        "error": "No active project set. Please use /selectproject first."
    }
    ```
-   **Error (Access Denied):** If the `file_path` attempts to access outside the project root.
    ```json
    {
        "error": "Access denied. Path is outside the active project directory."
    }
    ```
-   **Error (Unexpected):** For any other unexpected errors.
    ```json
    {
        "error": "An unexpected error occurred: [error_details]"
    }
    ```
