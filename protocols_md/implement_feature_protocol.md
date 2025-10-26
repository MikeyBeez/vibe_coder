# Implement Feature Protocol

## Purpose
This protocol outlines a structured approach for implementing new features within an active project, leveraging the available tools to create, modify, and verify code.

## Tools Used
- `list_project_files(path: str = ".")`: To list files in a directory.
- `read_project_file(file_path: str)`: To read the content of specific files.
- `write_project_file(file_path: str, content: str)`: To modify or create files.
- `search_project_files(pattern: str, path: str = ".")`: To find specific patterns in code.
- `run_linter_formatter(command: str, path: str = ".")`: To run linters and formatters for verification.

## Usage Steps
1.  **Understand Feature Requirements:** Clearly define the new feature, its functionality, and how it integrates with existing code. Identify any new files, functions, or classes that will be needed.
2.  **Identify Integration Points:** Use `list_project_files` and `search_project_files` to locate the areas in the existing codebase where the new feature will interact or be integrated.
    *   **Example:** `list_project_files(path="src/api")`
    *   **Example:** `search_project_files(pattern="UserAuthentication", path="src/")`
3.  **Read Relevant Code:** Use `read_project_file` to understand the context of the integration points and any existing logic that the new feature will build upon or modify.
    *   **Example:** `read_project_file(file_path="src/api/user_routes.py")`
4.  **Plan Implementation:** Outline the high-level and detailed steps for implementing the feature. This includes deciding on new file structures, function signatures, and data flows.
5.  **Create/Modify Files:** Use `write_project_file` to create new files for the feature or modify existing ones. This is the core step where the feature's code is written.
    *   **Example (New File):** `write_project_file(file_path="src/features/new_feature.py", content="[new_feature_code]")`
    *   **Example (Modify Existing):** `write_project_file(file_path="src/api/user_routes.py", content="[updated_user_routes_code]")`
6.  **Add Tests:** Proactively create or update unit/integration tests for the new feature to ensure its correctness and prevent regressions. (Note: The agent cannot directly execute arbitrary test commands without a specific tool for it, but this step is crucial for a complete development workflow and should be communicated to the user).
    *   **Example:** `write_project_file(file_path="tests/test_new_feature.py", content="[new_feature_tests]")`
7.  **Run Linters and Formatters:** Use `run_linter_formatter` to ensure the new code adheres to project standards.
    *   **Example:** `run_linter_formatter(command="ruff check src/features/new_feature.py")`
8.  **Verify Functionality:** Run tests (if a tool is available) and perform manual checks to ensure the feature works as expected.
9.  **Review and Iterate:** Review the implementation and repeat steps 2-8 if further adjustments or bug fixes are needed.

## Example Feature Implementation Scenario
**Goal:** Add a new API endpoint `/api/users/{id}/profile` to retrieve a user's profile.

1.  **Identify relevant API file:**
    ```json
    {
        "tool_call": {
            "name": "list_project_files",
            "arguments": {
                "path": "src/api"
            }
        }
    }
    ```
    (Assume `src/api/user_routes.py` is identified)

2.  **Read `user_routes.py`:**
    ```json
    {
        "tool_call": {
            "name": "read_project_file",
            "arguments": {
                "file_path": "src/api/user_routes.py"
            }
        }
    }
    ```
3.  **Write new endpoint code (hypothetical content):**
    ```python
    # New content to be added to src/api/user_routes.py
    @app.route("/api/users/<int:user_id>/profile")
    def get_user_profile(user_id):
        user = get_user_from_db(user_id)
        if user:
            return jsonify({"id": user.id, "name": user.name, "email": user.email})
        return jsonify({"message": "User not found"}), 404
    ```
4.  **Write the updated content back to the file:**
    ```json
    {
        "tool_call": {
            "name": "write_project_file",
            "arguments": {
                "file_path": "src/api/user_routes.py",
                "content": "[full_updated_content_of_user_routes.py_with_new_endpoint]"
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
                "command": "ruff check src/api/user_routes.py"
            }
        }
    }
    ```
