import os
from typing import Dict, Any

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
