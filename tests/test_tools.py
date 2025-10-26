import pytest
import os
import subprocess
from unittest.mock import patch, MagicMock
from app.tools import run_linter_formatter, read_project_file, write_project_file, delete_project_file, search_project_files, list_projects
import re

# Mock ProjectManager for testing purposes
class MockProjectManager:
    def __init__(self):
        self.active_project = None
        self.projects = {}

    def get_active_project(self):
        return self.active_project

    def set_active_project(self, project_name):
        if project_name in self.projects:
            self.active_project = self.projects[project_name]
            return {"success": True}
        return {"error": "Project not found"}

    def add_project(self, project_name, project_path, description=""):
        self.projects[project_name] = {"project_name": project_name, "project_path": project_path, "description": description}

    def list_projects(self):
        return list(self.projects.values())

# Patch the ProjectManager in app.tools
@pytest.fixture(autouse=True)
def mock_project_manager_patch():
    with patch('app.tools.project_manager', new_callable=MockProjectManager) as mock_pm:
        yield mock_pm

@pytest.fixture
def setup_active_project(mock_project_manager_patch, tmp_path):
    # Create a temporary project directory
    project_name = "test_project"
    project_path = tmp_path / project_name
    project_path.mkdir()

    mock_project_manager_patch.add_project(project_name, str(project_path))
    mock_project_manager_patch.set_active_project(project_name)
    return str(project_path)

def test_run_linter_formatter_no_active_project(mock_project_manager_patch):
    """Test run_linter_formatter when no active project is set."""
    mock_project_manager_patch.active_project = None
    result = run_linter_formatter("ruff check .")
    assert "error" in result
    assert "No active project set" in result["error"]

@patch('subprocess.run')
def test_run_linter_formatter_success(mock_subprocess_run, setup_active_project):
    """Test successful execution of a linter/formatter command."""
    mock_subprocess_run.return_value = MagicMock(
        stdout="Linter output success", stderr="", returncode=0
    )
    project_path = setup_active_project
    result = run_linter_formatter("ruff check .", path=".")
    assert result["success"] is True
    assert result["stdout"] == "Linter output success"
    assert result["stderr"] == ""
    mock_subprocess_run.assert_called_once_with(
        "ruff check .",
        cwd=project_path,
        shell=True,
        capture_output=True,
        text=True,
        check=True
    )

@patch('subprocess.run')
def test_run_linter_formatter_command_failure(mock_subprocess_run, setup_active_project):
    """Test when the linter/formatter command fails."""
    mock_subprocess_run.side_effect = subprocess.CalledProcessError(
        returncode=1, cmd="ruff check .", stderr="Linter error output"
    )
    project_path = setup_active_project
    result = run_linter_formatter("ruff check .", path=".")
    assert "error" in result
    assert "Command failed with exit code 1: Linter error output" in result["error"]
    mock_subprocess_run.assert_called_once()

def test_run_linter_formatter_invalid_path(mock_project_manager_patch, setup_active_project):
    """Test with an invalid path (outside project root)."""
    project_path = setup_active_project
    # Attempt to access a path outside the project root
    invalid_path = os.path.abspath(os.path.join(project_path, "../invalid_dir"))
    result = run_linter_formatter("ruff check .", path=invalid_path)
    assert "error" in result
    assert "Access denied. Path is outside the active project directory." in result["error"]

@patch('subprocess.run')
def test_run_linter_formatter_command_not_found(mock_subprocess_run, setup_active_project):
    """Test when the linter command is not found."""
    mock_subprocess_run.side_effect = FileNotFoundError("Command 'nonexistent_linter' not found")
    project_path = setup_active_project
    result = run_linter_formatter("nonexistent_linter .", path=".")
    assert "error" in result
    assert "Command 'nonexistent_linter' not found" in result["error"]
    mock_subprocess_run.assert_called_once()

def test_run_linter_formatter_target_path_not_directory(mock_project_manager_patch, setup_active_project, tmp_path):
    """Test when the target path is not a directory."""
    project_path = setup_active_project
    # Create a file instead of a directory
    file_path = os.path.join(project_path, "test_file.txt")
    with open(file_path, "w") as f:
        f.write("hello")

    result = run_linter_formatter("ruff check .", path="test_file.txt")
    assert "error" in result
    assert "Path 'test_file.txt' is not a valid directory." in result["error"]

def test_read_project_file_no_active_project(mock_project_manager_patch):
    """Test read_project_file when no active project is set."""
    mock_project_manager_patch.active_project = None
    result = read_project_file("test.txt")
    assert "error" in result
    assert "No active project set" in result["error"]

def test_read_project_file_success(setup_active_project, tmp_path):
    """Test successful reading of a file within the active project."""
    project_path = setup_active_project
    file_name = "test_file.txt"
    file_content = "Hello, Vibe Coder!"
    (tmp_path / "test_project" / file_name).write_text(file_content)

    result = read_project_file(file_name)
    assert result["success"] is True
    assert result["content"] == file_content

def test_read_project_file_nested_path_success(setup_active_project, tmp_path):
    """Test successful reading of a file in a nested directory within the active project."""
    project_path = setup_active_project
    nested_dir = tmp_path / "test_project" / "nested"
    nested_dir.mkdir()
    file_name = "nested_file.txt"
    file_content = "Content from nested file."
    (nested_dir / file_name).write_text(file_content)

    result = read_project_file(os.path.join("nested", file_name))
    assert result["success"] is True
    assert result["content"] == file_content

def test_read_project_file_not_a_file(setup_active_project, tmp_path):
    """Test read_project_file when the target path is a directory, not a file."""
    project_path = setup_active_project
    dir_name = "test_dir"
    (tmp_path / "test_project" / dir_name).mkdir()

    result = read_project_file(dir_name)
    assert "error" in result
    assert "is not a valid file" in result["error"]

def test_read_project_file_file_not_found(setup_active_project):
    """Test read_project_file when the specified file does not exist."""
    result = read_project_file("non_existent_file.txt")
    assert "error" in result
    assert "is not a valid file" in result["error"]

def test_read_project_file_outside_project_root(setup_active_project, tmp_path):
    """Test read_project_file when attempting to access a file outside the project root."""
    project_path = setup_active_project
    # Create a file outside the project directory
    outside_file = tmp_path / "outside.txt"
    outside_file.write_text("This should not be readable.")

    # Attempt to read it using a relative path that goes outside the project
    result = read_project_file(os.path.join("../", "outside.txt"))
    assert "error" in result
    assert "Access denied. Path is outside the active project directory." in result["error"]

def test_write_project_file_no_active_project(mock_project_manager_patch):
    """Test write_project_file when no active project is set."""
    mock_project_manager_patch.active_project = None
    result = write_project_file("test.txt", "some content")
    assert "error" in result
    assert "No active project set" in result["error"]

def test_write_project_file_new_file_success(setup_active_project, tmp_path):
    """Test successful writing to a new file within the active project."""
    project_path = setup_active_project
    file_name = "new_file.txt"
    file_content = "This is new content."

    result = write_project_file(file_name, file_content)
    assert result["success"] is True
    assert f"File '{file_name}' written successfully." in result["message"]
    assert (tmp_path / "test_project" / file_name).read_text() == file_content

def test_write_project_file_overwrite_existing_file_success(setup_active_project, tmp_path):
    """Test successful overwriting of an existing file within the active project."""
    project_path = setup_active_project
    file_name = "existing_file.txt"
    initial_content = "Initial content."
    new_content = "Overwritten content."
    (tmp_path / "test_project" / file_name).write_text(initial_content)

    result = write_project_file(file_name, new_content)
    assert result["success"] is True
    assert f"File '{file_name}' written successfully." in result["message"]
    assert (tmp_path / "test_project" / file_name).read_text() == new_content

def test_write_project_file_nested_directory_creation_success(setup_active_project, tmp_path):
    """Test that write_project_file creates nested directories if they don't exist."""
    project_path = setup_active_project
    nested_path = os.path.join("nested_dir", "deep_dir", "nested_file.txt")
    file_content = "Content in nested directory."

    result = write_project_file(nested_path, file_content)
    assert result["success"] is True
    assert f"File '{nested_path}' written successfully." in result["message"]
    assert (tmp_path / "test_project" / nested_path).read_text() == file_content

def test_write_project_file_outside_project_root(setup_active_project, tmp_path):
    """Test write_project_file when attempting to write outside the project root."""
    project_path = setup_active_project
    # Attempt to write a file outside the project directory
    outside_file_path = os.path.join("../", "outside_write.txt")
    file_content = "This should not be written."

    result = write_project_file(outside_file_path, file_content)
    assert "error" in result
    assert "Access denied. Path is outside the active project directory." in result["error"]
    assert not (tmp_path / "outside_write.txt").exists()

def test_delete_project_file_no_active_project(mock_project_manager_patch):
    """Test delete_project_file when no active project is set."""
    mock_project_manager_patch.active_project = None
    result = delete_project_file("test.txt")
    assert "error" in result
    assert "No active project set" in result["error"]

def test_delete_project_file_success(setup_active_project, tmp_path):
    """Test successful deletion of a file within the active project."""
    project_path = setup_active_project
    file_name = "file_to_delete.txt"
    (tmp_path / "test_project" / file_name).write_text("content")

    result = delete_project_file(file_name)
    assert result["success"] is True
    assert f"File '{file_name}' deleted successfully." in result["message"]
    assert not (tmp_path / "test_project" / file_name).exists()

def test_delete_project_file_directory_success(setup_active_project, tmp_path):
    """Test successful deletion of an empty directory within the active project."""
    project_path = setup_active_project
    dir_name = "empty_dir_to_delete"
    (tmp_path / "test_project" / dir_name).mkdir()

    result = delete_project_file(dir_name)
    assert result["success"] is True
    assert f"Empty directory '{dir_name}' deleted successfully." in result["message"]
    assert not (tmp_path / "test_project" / dir_name).exists()

def test_delete_project_file_non_empty_directory_failure(setup_active_project, tmp_path):
    """Test failure to delete a non-empty directory."""
    project_path = setup_active_project
    dir_name = "non_empty_dir"
    (tmp_path / "test_project" / dir_name).mkdir()
    (tmp_path / "test_project" / dir_name / "file.txt").write_text("content")

    result = delete_project_file(dir_name)
    assert "error" in result
    assert "is not empty" in result["error"]
    assert (tmp_path / "test_project" / dir_name).exists()

def test_delete_project_file_not_found(setup_active_project):
    """Test delete_project_file when the specified file/directory does not exist."""
    result = delete_project_file("non_existent_item.txt")
    assert "error" in result
    assert "does not exist" in result["error"]

def test_delete_project_file_outside_project_root(setup_active_project, tmp_path):
    """Test delete_project_file when attempting to delete outside the project root."""
    project_path = setup_active_project
    # Create a file outside the project directory
    outside_file = tmp_path / "outside_delete.txt"
    outside_file.write_text("This should not be deleted.")

    # Attempt to delete it using a relative path that goes outside the project
    result = delete_project_file(os.path.join("../", "outside_delete.txt"))
    assert "error" in result
    assert "Access denied. Path is outside the active project directory." in result["error"]
    assert (tmp_path / "outside_delete.txt").exists()

def test_search_project_files_no_active_project(mock_project_manager_patch):
    """Test search_project_files when no active project is set."""
    mock_project_manager_patch.active_project = None
    result = search_project_files("pattern")
    assert "error" in result
    assert "No active project set" in result["error"]

def test_search_project_files_success(setup_active_project, tmp_path):
    """Test successful searching for a pattern in files within the active project."""
    project_path = setup_active_project
    (tmp_path / "test_project" / "file1.txt").write_text("line one\nline two pattern\nline three")
    (tmp_path / "test_project" / "file2.py").write_text("import os\ndef my_pattern_func():\n    pass")

    result = search_project_files("pattern")
    assert result["success"] is True
    assert len(result["matches"]) == 2
    assert {'file_path': 'file1.txt', 'line_number': 2, 'line_content': 'line two pattern'} in result["matches"]
    assert {'file_path': 'file2.py', 'line_number': 2, 'line_content': 'def my_pattern_func():'} in result["matches"]

def test_search_project_files_nested_directory(setup_active_project, tmp_path):
    """Test searching for a pattern in files within a nested directory."""
    project_path = setup_active_project
    nested_dir = tmp_path / "test_project" / "nested"
    nested_dir.mkdir()
    (nested_dir / "nested_file.txt").write_text("nested pattern here")

    result = search_project_files("nested pattern", path="nested")
    assert result["success"] is True
    assert len(result["matches"]) == 1
    assert {'file_path': os.path.join("nested", "nested_file.txt"), 'line_number': 1, 'line_content': 'nested pattern here'} in result["matches"]

def test_search_project_files_no_match(setup_active_project, tmp_path):
    """Test search_project_files when no pattern is found."""
    project_path = setup_active_project
    (tmp_path / "test_project" / "file.txt").write_text("no match here")

    result = search_project_files("nonexistent")
    assert result["success"] is True
    assert len(result["matches"]) == 0

def test_search_project_files_invalid_path(setup_active_project, tmp_path):
    """Test search_project_files with an invalid path (outside project root)."""
    project_path = setup_active_project
    invalid_path = os.path.abspath(os.path.join(project_path, "../invalid_dir"))
    result = search_project_files("pattern", path=invalid_path)
    assert "error" in result
    assert "Access denied. Path is outside the active project directory." in result["error"]

def test_search_project_files_target_path_not_directory(setup_active_project, tmp_path):
    """Test search_project_files when the target path is a file, not a directory."""
    project_path = setup_active_project
    file_path = (tmp_path / "test_project" / "a_file.txt")
    file_path.write_text("content")

    result = search_project_files("content", path="a_file.txt")
    assert "error" in result
    assert "is not a valid directory" in result["error"]

def test_list_projects_success(mock_project_manager_patch):
    """Test successful listing of projects."""
    mock_project_manager_patch.add_project("project1", "/path/to/project1")
    mock_project_manager_patch.add_project("project2", "/path/to/project2")

    result = list_projects()
    assert result["success"] is True
    assert "project1" in result["projects"]
    assert "project2" in result["projects"]
    assert len(result["projects"]) == 2

def test_list_projects_no_projects(mock_project_manager_patch):
    """Test listing projects when no projects are in the database."""
    result = list_projects()
    assert result["success"] is True
    assert len(result["projects"]) == 0
