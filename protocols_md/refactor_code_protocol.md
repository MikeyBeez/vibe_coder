# Refactor Code Protocol

## Purpose
This protocol outlines a structured approach for refactoring code within an active project, leveraging the available tools to analyze, modify, and verify changes.

## Tools Used
- `list_project_files(path: str = ".")`: To list files in a directory.
- `read_project_file(file_path: str)`: To read the content of specific files.
- `write_project_file(file_path: str, content: str)`: To modify or create files.
- `search_project_files(pattern: str, path: str = ".")`: To find specific patterns in code.
- `run_linter_formatter(command: str, path: str = ".")`: To run linters and formatters for verification.

## Usage Steps
1.  **Understand the Refactoring Goal:** Clearly define what needs to be refactored and why (e.g., improve readability, reduce duplication, enhance performance, fix a design flaw).
2.  **Identify Relevant Files:** Use `list_project_files` and `search_project_files` to locate the files and code sections that are part of the refactoring scope.
    *   **Example:** `list_project_files(path="src/components")`
    *   **Example:** `search_project_files(pattern="old_function_name", path="src/")`
3.  **Read and Analyze Code:** Use `read_project_file` to get the content of the identified files for detailed analysis.
    *   **Example:** `read_project_file(file_path="src/utils.py")`
4.  **Plan the Changes:** Based on the analysis, formulate a precise plan for the code modifications. Consider breaking down large refactorings into smaller, manageable steps.
5.  **Implement Changes:** Use `write_project_file` to apply the refactoring changes to the code. This might involve:
    *   Renaming variables or functions.
    *   Extracting methods or classes.
    *   Simplifying complex logic.
    *   Updating imports or dependencies.
    *   **Example:** `write_project_file(file_path="src/utils.py", content="[new_content_of_utils.py]")`
6.  **Run Linters and Formatters:** After making changes, use `run_linter_formatter` to ensure code quality and adherence to style guides.
    *   **Example:** `run_linter_formatter(command="ruff check .", path=".")`
    *   **Example:** `run_linter_formatter(command="black .", path="src/")`
7.  **Run Tests:** If applicable, run existing unit or integration tests to verify that the refactoring has not introduced any regressions. (Note: The agent cannot directly execute arbitrary test commands without a specific tool for it, but this step is crucial for a complete refactoring workflow and should be communicated to the user).
8.  **Review and Iterate:** Review the changes and repeat steps 2-7 if further adjustments are needed.

## Example Refactoring Scenario
**Goal:** Rename a function `old_calculate_total` to `calculate_final_amount` in `src/billing.py`.

1.  **Search for the old function name:**
    ```json
    {
        "tool_call": {
            "name": "search_project_files",
            "arguments": {
                "pattern": "old_calculate_total",
                "path": "src/billing.py"
            }
        }
    }
    ```
2.  **Read the file content:**
    ```json
    {
        "tool_call": {
            "name": "read_project_file",
            "arguments": {
                "file_path": "src/billing.py"
            }
        }
    }
    ```
3.  **Identify and replace the function name (hypothetical content):**
    ```python
    # Original content snippet from src/billing.py
    def old_calculate_total(items, tax_rate):
        # ... logic ...
        return total
    ```
    **New content snippet:**
    ```python
    def calculate_final_amount(items, tax_rate):
        # ... logic ...
        return total
    ```
4.  **Write the updated content back to the file:**
    ```json
    {
        "tool_call": {
            "name": "write_project_file",
            "arguments": {
                "file_path": "src/billing.py",
                "content": "[full_updated_content_of_billing.py_with_renamed_function]"
            }
        }
    }
    ```
5.  **Run linter/formatter:**
    ```json
    {
        "tool_call": {
            "name": "run_linter_formatter",
            "arguments": {
                "command": "ruff check src/billing.py"
            }
        }
    }
    ```
