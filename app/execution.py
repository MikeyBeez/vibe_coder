# ~/vibe_coder/app/execution.py

import subprocess
from typing import Tuple

class CodeExecutor:
    """
    Handles the execution of Python code in a secure subprocess.
    """
    def __init__(self, workspace_path: str = "workspace/script.py"):
        """
        Initializes the executor with a path to the script file.

        Args:
            workspace_path: The file where generated code will be written and executed.
        """
        self.script_path = workspace_path

    def run(self, code: str) -> Tuple[str, str]:
        """
        Writes the given code to a file and executes it in a subprocess.

        Args:
            code: A string containing the Python code to execute.

        Returns:
            A tuple containing (stdout, stderr) from the execution.
        """
        try:
            # Write the generated code to the designated script file.
            with open(self.script_path, "w") as f:
                f.write(code)

            # Execute the script using a subprocess.
            # `capture_output=True` grabs stdout and stderr.
            # `text=True` decodes them as strings.
            # `check=True` will raise an exception if the script returns a non-zero exit code.
            result = subprocess.run(
                ["python3", self.script_path],
                capture_output=True,
                text=True,
                check=False  # We set check=False to handle errors gracefully ourselves
            )

            stdout = result.stdout
            stderr = result.stderr

            return stdout, stderr

        except FileNotFoundError:
            return "", f"Error: The Python interpreter 'python3' was not found."
        except Exception as e:
            return "", f"An unexpected error occurred during execution: {e}"

