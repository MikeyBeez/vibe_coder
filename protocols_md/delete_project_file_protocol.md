# Delete Project File Protocol

## Purpose
This protocol outlines the steps for using the `delete_project_file` tool to delete a specified file or empty directory within the active project directory.

## Tool
`delete_project_file(file_path: str)`

## Arguments
- `file_path` (str): A relative path to the file or directory within the active project that you want to delete.

## Usage Steps
1.  **Ensure Active Project:** Before using this tool, ensure that an active project is set using the `/selectproject` command or by a previous step in a workflow that sets the active project.
2.  **Specify File Path:** Provide the `file_path` argument as a relative path from the active project's root directory to the target file or directory.
3.  **Execute Tool:** Call the `delete_project_file` tool with the specified `file_path`.

## Example

```json
{
    "tool_call": {
        "name": "delete_project_file",
        "arguments": {
            "file_path": "src/old_file.py"
        }
    }
}
```

## Expected Output
-   **Success (File):** A dictionary containing `"success": True` and a `"message"` indicating the file was deleted successfully.
    ```json
    {
        "success": True,
        "message": "File 'src/old_file.py' deleted successfully."
    }
    ```
-   **Success (Empty Directory):** A dictionary containing `"success": True` and a `"message"` indicating the empty directory was deleted successfully.
    ```json
    {
        "success": True,
        "message": "Empty directory 'src/empty_dir/' deleted successfully."
    }
    ```
-   **Error (No Active Project):** If no active project is set.
    ```json
    {
        "error": "No active project set. Please use /selectproject first."
    }
    ```
-   **Error (Non-Empty Directory):** If the `file_path` points to a non-empty directory.
    ```json
    {
        "error": "Directory 'src/non_empty_dir/' is not empty. Only empty directories can be deleted."
    }
    ```
-   **Error (Not Found):** If the `file_path` does not exist.
    ```json
    {
        "error": "Path 'non_existent_item.txt' does not exist or is not a file/directory."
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
