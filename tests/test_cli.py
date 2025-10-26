import pytest
from app.cli import AgentCLI
from rich.markdown import Markdown
from rich.console import Console

# Mock dependencies to allow AgentCLI to be instantiated without a full environment
class MockProjectManager:
    def __init__(self):
        self.projects = {}

    def sync_workspace_projects(self, workspace_dir):
        pass

    def get_project(self, project_name):
        return self.projects.get(project_name)

    def add_project(self, project_name, path, description):
        self.projects[project_name] = {"project_name": project_name, "project_path": path, "description": description, "is_active": False}

    def get_active_project(self):
        return None

class MockAgent:
    def __init__(self, project_manager):
        pass

    def get_current_model_name(self):
        return "mock_model"

    def process_prompt(self, prompt):
        yield {"type": "final_response", "text": f"Mock response to: {prompt}", "code": ""}

class MockProtocolManager:
    def __init__(self):
        pass

    def get_protocol(self, protocol_name):
        return None

    def sync_from_markdown_directory(self):
        pass

# Patch the dependencies in app.cli for testing
import app.cli
app.cli.ProjectManager = MockProjectManager
app.cli.Agent = MockAgent
app.cli.ProtocolManager = MockProtocolManager

def test_agent_cli_instantiation():
    """Test that AgentCLI can be instantiated without errors."""
    cli = AgentCLI()
    assert cli is not None
    assert isinstance(cli.project_manager, MockProjectManager)
    assert isinstance(cli.agent, MockAgent)
    assert isinstance(cli.protocol_manager, MockProtocolManager)

def test_process_input_command_help():
    """Test processing of the /help command."""
    cli = AgentCLI()
    # Mock _render_panel to capture output
    captured_content = []
    original_render_panel = cli._render_panel

    def mock_render_panel(content, title, style):
        captured_content.append(content)

    cli._render_panel = mock_render_panel

    result = cli._process_input("/help")
    assert result is True
    assert any("[bold]Available Commands:[/bold]" in content for content in captured_content)

    cli._render_panel = original_render_panel # Restore original method

    def test_process_input_agent_prompt():
        """Test processing of a regular agent prompt."""
        cli = AgentCLI()
        # Mock _render_panel to capture output
        captured_content = []
        original_render_panel = cli._render_panel

        def mock_render_panel(content, title, style):
            captured_content.append(content)

        cli._render_panel = mock_render_panel

        result = cli._process_input("hello agent")
        assert result is True
        console = Console()
        assert any("Mock response to: hello agent" in (console.export_text(content) if isinstance(content, Markdown) else str(content)) for content in captured_content)

        cli._render_panel = original_render_panel # Restore original method
