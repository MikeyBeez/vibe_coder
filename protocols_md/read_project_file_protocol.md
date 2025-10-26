# Read Project File Protocol

## Purpose
This protocol outlines the steps for using the `read_project_file` tool to read the content of a specified file within the active project directory.

## Tool
`read_project_file(file_path: str)`

## Arguments
- `file_path` (str): A relative path to the file within the active project that you want to read.

## Usage Steps
1.  **Ensure Active Project:** Before using this tool, ensure that an active project is set using the `/selectproject` command or by a previous step in a workflow that sets the active project.
2.  **Specify File Path:** Provide the `file_path` argument as a relative path from the active project's root directory to the target file.
3.  **Execute Tool:** Call the `read_project_file` tool with the specified `file_path`.

## Example

```json
{
    "tool_call": {
        "name": "read_project_file",
        "arguments": {
            "file_path": "src/main.py"
        }
    }
}
```

## Expected Output
-   **Success:** A dictionary containing `"success": True` and the `"content"` of the file.
    ```json
    {
        "success": True,
        "content": "print(\"Hello, World!\")\n"
    }
    ```
-   **Error (No Active Project):** If no active project is set.
    ```json
    {
        "error": "No active project set. Please use /selectproject first."
    }
    ```
-   **Error (File Not Found/Invalid Path):** If the `file_path` does not point to a valid file within the active project or attempts to access outside the project root.
    ```json
    {
        "error": "Path 'non_existent_file.txt' is not a valid file."
    }
    ```
-   **Error (Unexpected):** For any other unexpected errors.
    ```json
    {
        "error": "An unexpected error occurred: [error_details]"
    }
    ```
