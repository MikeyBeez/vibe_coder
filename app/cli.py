import json
import shutil
import subprocess
import os
import re
import readline

from rich.console import Console
from rich.prompt import Prompt
from rich.panel import Panel
from rich.syntax import Syntax
from rich.markdown import Markdown

from .agent import Agent
from .protocol_manager import ProtocolManager
from .project_manager import ProjectManager

HISTORY_FILE = os.path.expanduser("~/.vibe_coder_history")


class AgentCLI:
    """A rich-powered command-line interface for the Vibe Coder agent."""

    def __init__(self):
        self.console = Console()
        self.project_manager = ProjectManager()
        self.agent = Agent(self.project_manager)
        self.protocol_manager = ProtocolManager()

        from .tools import WORKSPACE_DIR
        self.project_manager.sync_workspace_projects(WORKSPACE_DIR)

        vibe_coder_path = os.getcwd()
        if not self.project_manager.get_project("vibe_coder"):
            self.project_manager.add_project("vibe_coder", vibe_coder_path, "The main Vibe Coder project.")

        if os.path.exists(HISTORY_FILE):
            readline.read_history_file(HISTORY_FILE)

    def _get_status_info(self) -> str:
        """Generates the status line content."""
        active_project = self.project_manager.get_active_project()
        project_name = active_project["project_name"] if active_project else "None"
        model_name = self.agent.get_current_model_name()
        token_info = "(Tokens: N/A)"

        return f"[bold blue]Project:[/bold blue] {project_name} | [bold green]Model:[/bold green] {model_name} {token_info}"

    def _render_panel(self, content, title, style):
        """Renders content within a styled Rich panel."""
        self.console.print(Panel(content, title=title, style=style, border_style=style, expand=False))

    def _execute_protocol(self, protocol_name: str):
        """Loads and executes a protocol from the database, handling UI interactions."""
        protocol_data = self.protocol_manager.get_protocol(protocol_name)

        if not protocol_data:
            self._render_panel(f"Error: Protocol '{protocol_name}' not found.", "[System Error]", "red")
            return

        markdown_content = protocol_data["content"]
        json_match = re.search(r'```json\n(.*?)\n```', markdown_content, re.DOTALL)

        protocol_steps_json = None
        fuzzy_notes_content = markdown_content

        if json_match:
            protocol_steps_json = json_match.group(1)
            fuzzy_notes_content = markdown_content[:json_match.start()] + markdown_content[json_match.end():]

        if fuzzy_notes_content.strip():
            self.agent.chat_history.append({"role": "protocol_context", "content": fuzzy_notes_content.strip()})

        if not protocol_steps_json:
            self._render_panel(f"Error: No JSON steps block found in protocol '{protocol_name}'.", "[System Error]", "red")
            return

        try:
            protocol = json.loads(protocol_steps_json)
        except json.JSONDecodeError as e:
            self._render_panel(f"Error parsing JSON steps in protocol '{protocol_name}': {e}", "[System Error]", "red")
            return

        self._render_panel(f"Executing Protocol: {protocol.get('protocol_name', protocol_name)}", "[Protocol Engine]", "bold blue")

        context = {}

        for step in protocol.get("steps", []):
            step_id, step_type = step.get("step_id"), step.get("type")
            self._render_panel(f"Executing Step: {step.get('name')}", f"[Protocol Step: {step_id}]", "blue")

            try:
                if step_type == "interaction":
                    user_input = Prompt.ask(f"[bold yellow]{step.get('prompt')}[/bold yellow]")
                    context[step_id] = {"user_input": user_input}

                elif step_type == "tool_call":
                    resolved_args = {}
                    for key, value in step.get("arguments", {}).items():
                        if isinstance(value, str) and value.startswith("{") and value.endswith("}"):
                            parts = value[1:-1].split('.')
                            resolved_args[key] = context.get(parts[0], {}).get(parts[1])
                        else:
                            resolved_args[key] = value

                    tool_result = self.agent._execute_tool_call({"name": step["tool_name"], "arguments": resolved_args})
                    self._render_panel(json.dumps(tool_result, indent=2), "[Tool Result]", "yellow")

                    if tool_result.get("error"):
                        self._render_panel(f"Error in step {step_id}: {tool_result['error']}", "[Protocol Error]", "red")
                        return

                    context[step_id] = {}
                    for out_key, out_val_str in step.get("outputs", {}).items():
                        if isinstance(out_val_str, str) and out_val_str.startswith("{") and out_val_str.endswith("}"):
                            ref_key = out_val_str[1:-1].split('.')[1]
                            context[step_id][out_key] = tool_result.get(ref_key)

                elif step_type == "response":
                    message = step.get("message", "")
                    for key, value in context.items():
                        for sub_key, sub_value in value.items():
                            message = message.replace(f"{{{key}.{sub_key}}}", str(sub_value))
                    self._render_panel(Markdown(message), "[Protocol Response]", "green")

            except Exception as e:
                self._render_panel(f"An unexpected error occurred during step {step_id}: {e}", "[Protocol Error]", "red")
                return

        self._render_panel(f"Protocol '{protocol.get('protocol_name', protocol_name)}' finished.", "[Protocol Engine]", "bold blue")

    def handle_command(self, command_line: str) -> bool:
        """Handles slash commands."""
        cmd = command_line.strip().split(' ', 1)[0].lower()

        if cmd == "/help":
            help_text = """
[bold]Available Commands:[/bold]
  /help               - Show this help message
  /newproject         - Start the workflow to create a new project
  /selectproject      - List projects and set one as active
  /listprojects       - List all managed projects
  /syncprotocols      - Sync Markdown protocols from 'protocols_md' to the database
  /copy               - Copy the last context to the system clipboard
  /run                - Run the last generated code block
  /edit               - Edit the last generated code block in vim
  /model              - Cycle to the next model
  /ollama, /flash, /pro - Switch to a specific model
  /quit, /bye         - Exit the application
            """
            self._render_panel(help_text, "[Help]", "blue")

        elif cmd == "/newproject":
            self._execute_protocol("new_project_workflow")

        elif cmd == "/selectproject":
            self._execute_protocol("list_and_select_project")

        elif cmd == "/listprojects":
            projects = self.project_manager.list_projects()
            if projects:
                project_list_str = "\n".join([f"- {p['project_name']} (Active: {bool(p['is_active'])}) [Path: {p['project_path']}]" for p in projects])
                self._render_panel(f"Managed Projects:\n{project_list_str}", "[Projects]", "blue")
            else:
                self._render_panel("No projects currently managed.", "[Projects]", "yellow")

        elif cmd == "/syncprotocols":
            self.protocol_manager.sync_from_markdown_directory()
            self._render_panel("Protocols synced successfully.", "[System]", "green")

        elif cmd == "/copy":
            pass

        elif cmd == "/run":
            self._render_panel("Executing last generated code...", "[System]", "yellow")
            stdout, stderr = self.agent.run_last_code()
            if stdout is None and stderr is None:
                self._render_panel("No code has been generated yet to run.", "[System]", "yellow")
            else:
                if stdout:
                    self._render_panel(stdout, "[Execution Output]", "bold white")
                if stderr:
                    self._render_panel(stderr, "[Execution Error]", "bold red")

        elif cmd == "/edit":
            if not self.agent.last_code:
                self._render_panel("No code has been generated yet to edit.", "[System]", "yellow")
            else:
                script_path = self.agent.executor.script_path
                with open(script_path, "w") as f:
                    f.write(self.agent.last_code)
                try:
                    subprocess.run(["vim", script_path], check=True)
                    with open(script_path, "r") as f:
                        self.agent.last_code = f.read()
                    self._render_panel("Code updated from editor. Use /run to execute.", "[System]", "green")
                except Exception as e:
                    self._render_panel(f"Failed to open vim: {e}", "[System Error]", "red")

        elif cmd == "/model":
            self.agent.cycle_model()
            self._render_panel(f"Model switched to {self.agent.get_current_model_name()}", "[System]", "green")

        elif cmd in ["/ollama", "/flash", "/pro"]:
            self.agent.set_model_by_name(cmd[1:])
            self._render_panel(f"Model switched to {self.agent.get_current_model_name()}", "[System]", "green")

        elif cmd in ["/quit", "/bye"]:
            return False
        else:
            self._render_panel(f"Unknown command: {cmd}", "[System]", "red")

        return True

    def run(self):
        """The main loop for the command-line interface."""
        self._render_panel(f"[bold magenta]BOB[/bold magenta]", title="[System]", style="bold blue")

        while True:
            try:
                self.console.print(self._get_status_info())
                prompt = Prompt.ask("[bold]>[/bold] [dim](/help for commands)[/dim]")

                if prompt.startswith("/"):
                    if not self.handle_command(prompt):
                        break
                else:
                    self._render_panel(prompt, "[User Prompt]", "blue")
                    with self.console.status("[bold green]Bob is pondering the mysteries of code...[/bold green]"):
                        for event in self.agent.process_prompt(prompt):
                            if event["type"] == "tool_call":
                                self._render_panel(json.dumps(event["call"], indent=2), "[Tool Call]", "yellow")
                                tool_name = event["call"]["name"]
                                tool_args = event["call"]["arguments"]
                                tool_result = self.agent._execute_tool_call({"name": tool_name, "arguments": tool_args})
                                self._render_panel(json.dumps(tool_result, indent=2), "[Tool Result]", "yellow")
                                if tool_result.get("error"):
                                    self._render_panel(f"Error executing tool {tool_name}: {tool_result['error']}", "[Tool Error]", "red")
                            elif event["type"] == "tool_result":
                                self._render_panel(json.dumps(event["result"], indent=2), "[Tool Result]", "yellow")
                            elif event["type"] == "final_response":
                                if event["text"]:
                                    self._render_panel(Markdown(event["text"]), "[Agent Response]", "cyan")
                                if event["code"]:
                                    self._render_panel(Syntax(event["code"], "python", theme="monokai", line_numbers=True), "[Generated Code]", "magenta")
                            elif event["type"] == "error":
                                self._render_panel(event["content"], "[System Error]", "red")

            except KeyboardInterrupt:
                self.console.print("\nExiting.")
                break
            except Exception as e:
                self.console.print(f"[bold red]An unexpected error occurred: {e}[/bold red]")

        readline.write_history_file(HISTORY_FILE)
