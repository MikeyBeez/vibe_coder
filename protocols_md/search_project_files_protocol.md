# Search Project Files Protocol

## Purpose
This protocol outlines the steps for using the `search_project_files` tool to search for a regular expression pattern within the content of files in the active project directory.

## Tool
`search_project_files(pattern: str, path: str = ".")`

## Arguments
- `pattern` (str): The regular expression (regex) pattern to search for within file contents.
- `path` (str): A relative path within the active project to start the search from. Defaults to the root (".").

## Usage Steps
1.  **Ensure Active Project:** Before using this tool, ensure that an active project is set using the `/selectproject` command or by a previous step in a workflow that sets the active project.
2.  **Specify Pattern and Path:** Provide the `pattern` argument as a regular expression and optionally the `path` argument as a relative path from the active project's root directory to start the search from.
3.  **Execute Tool:** Call the `search_project_files` tool with the specified `pattern` and `path`.

## Example

```json
{
    "tool_call": {
        "name": "search_project_files",
        "arguments": {
            "pattern": "def\s+my_function",
            "path": "src/"
        }
    }
}
```

## Expected Output
-   **Success:** A dictionary containing `"success": True` and a `"matches"` list. Each match is a dictionary with `"file_path"`, `"line_number"`, and `"line_content"`.
    ```json
    {
        "success": True,
        "matches": [
            {
                "file_path": "src/main.py",
                "line_number": 5,
                "line_content": "def my_function():"
            },
            {
                "file_path": "src/utils.py",
                "line_number": 10,
                "line_content": "def another_function(arg):"
            }
        ]
    }
    ```
-   **Error (No Active Project):** If no active project is set.
    ```json
    {
        "error": "No active project set. Please use /selectproject first."
    }
    ```
-   **Error (Invalid Path):** If the `path` is not a valid directory or attempts to access outside the project root.
    ```json
    {
        "error": "Path 'invalid_dir/' is not a valid directory."
    }
    ```
-   **Error (Unexpected):** For any other unexpected errors.
    ```json
    {
        "error": "An unexpected error occurred during search: [error_details]"
    }
    ```
