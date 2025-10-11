import sqlite3
import os
from datetime import datetime
from typing import List, Dict, Any
import shutil

DATABASE_FILE = "vibe_coder.db"
PROJECTS_TABLE = "projects"

class ProjectManager:
    """Manages project metadata, including database interaction."""

    def __init__(self, db_file: str = DATABASE_FILE):
        self.db_file = db_file
        self._initialize_db()

    def _initialize_db(self):
        """Initializes the SQLite database and creates the projects table if it doesn't exist."""
        with sqlite3.connect(self.db_file) as conn:
            cursor = conn.cursor()
            cursor.execute(f"""
                CREATE TABLE IF NOT EXISTS {PROJECTS_TABLE} (
                    project_name TEXT PRIMARY KEY,
                    project_path TEXT NOT NULL UNIQUE,
                    description TEXT,
                    last_accessed DATETIME,
                    is_active INTEGER DEFAULT 0
                )
            """)
            conn.commit()
        print(f"Database initialized and '{PROJECTS_TABLE}' table ensured.")

    def add_project(self, project_name: str, project_path: str, description: str = "") -> Dict[str, Any]:
        """
        Adds a new project to the database.
        If a project with the same name or path already exists, it will return an error.
        """
        with sqlite3.connect(self.db_file) as conn:
            cursor = conn.cursor()
            try:
                now = datetime.now().isoformat()
                cursor.execute(f"""
                    INSERT INTO {PROJECTS_TABLE} 
                    (project_name, project_path, description, last_accessed, is_active)
                    VALUES (?, ?, ?, ?, 0)
                """, (project_name, project_path, description, now))
                conn.commit()
                return {"success": True, "message": f"Project '{project_name}' added."}
            except sqlite3.IntegrityError as e:
                return {"error": f"Project with this name or path already exists: {e}"}
            except Exception as e:
                return {"error": f"Failed to add project: {e}"}

    def get_project(self, project_name: str) -> Dict[str, Any] | None:
        """
        Retrieves a project from the database by name.
        """
        with sqlite3.connect(self.db_file) as conn:
            conn.row_factory = sqlite3.Row # Return rows as dicts
            cursor = conn.cursor()
            cursor.execute(f"SELECT * FROM {PROJECTS_TABLE} WHERE project_name = ?", (project_name,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def list_projects(self) -> List[Dict[str, Any]]:
        """
        Lists all projects in the database.
        """
        with sqlite3.connect(self.db_file) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute(f"SELECT project_name, project_path, description, last_accessed, is_active FROM {PROJECTS_TABLE} ORDER BY last_accessed DESC")
            return [dict(row) for row in cursor.fetchall()]

    def set_active_project(self, project_name: str) -> Dict[str, Any]:
        """
        Sets a project as active and deactivates all others.
        """
        with sqlite3.connect(self.db_file) as conn:
            cursor = conn.cursor()
            try:
                # Deactivate all other projects
                cursor.execute(f"UPDATE {PROJECTS_TABLE} SET is_active = 0 WHERE is_active = 1")
                
                # Activate the selected project
                cursor.execute(f"UPDATE {PROJECTS_TABLE} SET is_active = 1, last_accessed = ? WHERE project_name = ?", 
                               (datetime.now().isoformat(), project_name))
                conn.commit()
                if cursor.rowcount == 0:
                    return {"error": f"Project '{project_name}' not found."}
                return {"success": True, "message": f"Project '{project_name}' set as active."}
            except Exception as e:
                return {"error": f"Failed to set active project: {e}"}

    def get_active_project(self) -> Dict[str, Any] | None:
        """
        Retrieves the currently active project.
        """
        with sqlite3.connect(self.db_file) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute(f"SELECT * FROM {PROJECTS_TABLE} WHERE is_active = 1")
            row = cursor.fetchone()
            return dict(row) if row else None

    def sync_workspace_projects(self, workspace_dir: str) -> Dict[str, Any]:
        """
        Scans the workspace directory for projects and adds them to the database if not already present.
        """
        print(f"Scanning '{workspace_dir}' for projects...")
        added_count = 0
        errors = []
        if not os.path.exists(workspace_dir):
            return {"error": f"Workspace directory '{workspace_dir}' does not exist."}

        for item_name in os.listdir(workspace_dir):
            item_path = os.path.join(workspace_dir, item_name)
            if os.path.isdir(item_path) and not item_name.startswith("."):
                # Check if already in DB
                if not self.get_project(item_name):
                    result = self.add_project(item_name, item_path, f"Project found in {workspace_dir}")
                    if result.get("success"):
                        added_count += 1
                    else:
                        errors.append(f"Failed to add project '{item_name}': {result.get('error')}")
        
        message = f"Finished syncing from '{workspace_dir}'. Added {added_count} new projects."
        if errors:
            message += f" Errors: {'; '.join(errors)}"
        return {"success": True, "message": message, "added_count": added_count, "errors": errors}


if __name__ == "__main__":
    # Example Usage:
    manager = ProjectManager()
    
    # Add some dummy projects
    print("\nAdding dummy projects:")
    print(manager.add_project("my-app", "/home/user/vibe_coder/workspace/my-app", "A sample application"))
    print(manager.add_project("another-app", "/home/user/vibe_coder/workspace/another-app", "Another sample"))
    print(manager.add_project("vibe_coder", "/home/bee/vibe_coder", "The main vibe_coder project itself"))

    # List projects
    print("\nAll Projects:")
    for p in manager.list_projects():
        print(p)

    # Set one active
    print("\nSetting 'my-app' as active:")
    print(manager.set_active_project("my-app"))

    # Get active project
    print("\nActive Project:")
    print(manager.get_active_project())

    # Sync from a dummy workspace directory (create it first)
    dummy_workspace = "./dummy_workspace"
    os.makedirs(dummy_workspace, exist_ok=True)
    os.makedirs(os.path.join(dummy_workspace, "new_project_from_sync"), exist_ok=True)
    print(f"\nSyncing from '{dummy_workspace}':")
    print(manager.sync_workspace_projects(dummy_workspace))
    shutil.rmtree(dummy_workspace) # Clean up dummy workspace

    print("\nAll Projects after sync:")
    for p in manager.list_projects():
        print(p)
