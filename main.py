# ~/vibe_coder/main.py

import os
import subprocess
import json
import shutil
from dotenv import load_dotenv

from rich.console import Console
from rich.prompt import Prompt
from rich.panel import Panel
from rich.syntax import Syntax
from rich.markdown import Markdown

# Import the classes we built
from app.llm_connectors import LLMService
from app.execution import CodeExecutor
from app.tools import AVAILABLE_TOOLS, TOOL_DESCRIPTIONS

# --- Model Configuration ---
AVAILABLE_MODELS = [
    {"name": "Ollama (codellama)", "type": "ollama", "model_id": "codellama:latest"},
    {"name": "Gemini (Flash)", "type": "gemini", "model_id": "gemini-2.5-flash"},
    {"name": "Gemini (Pro)", "type": "gemini", "model_id": "gemini-2.5-pro"},
]

# --- System Prompt ---
SYSTEM_PROMPT_TEMPLATE = (
    "You are an expert Python coding agent named Vibe Coder. Your purpose is to be a helpful assistant in a rapid, iterative development workflow. "
    "Your primary directive is to write and execute code to answer user requests. You must follow this reasoning process:\n"
    "1.  **Analyze the Request:** Understand the user's ultimate goal.\n"
    "2.  **Use Tools First:** Before writing any code or answering questions about the local environment (files, directories, system state), you **MUST** use a tool to get accurate, real-time information. **DO NOT GUESS OR HALLUCINATE ANSWERS.** If you need to know what files are in a directory, you must use the `list_project_files` tool.\n"
    "3.  **Tool Call Procedure:** To use a tool, you must respond with **ONLY** a JSON object with a single key 'tool_call'.\n"
    "4.  **Synthesize Final Answer:** After you receive a `[Tool Result]`, your next and final job is to synthesize that information into a human-readable answer. If the original request also asked for code, you should now provide an explanation and the code, using the information you gathered from the tool.\n"
    "5.  **Code Generation:** When you provide code, first give a brief explanation, then provide the complete, executable Python code within a single markdown code block.\n"
    "{tool_descriptions}"
)

class AgentCLI:
    """A rich-powered command-line interface for the Vibe Coder agent."""

    def __init__(self):
        self.console = Console()
        self.llm_service = LLMService()
        self.executor = CodeExecutor()
        
        # State Management
        self.model_index = 0
        self.last_code = ""
        self.last_stdout = ""
        self.last_stderr = ""
        
        system_prompt = SYSTEM_PROMPT_TEMPLATE.format(tool_descriptions=TOOL_DESCRIPTIONS)
        self.chat_history = [{"role": "system", "content": system_prompt}]
        
    def _render_panel(self, content, title, style):
        """Helper to render a styled panel."""
        self.console.print(Panel(content, title=title, style=style, border_style=style))

    def _execute_tool_call(self, tool_call: dict):
        tool_name = tool_call.get("name")
        tool_args = tool_call.get("arguments", {})
        self._render_panel(f"Executing tool '{tool_name}' with arguments: {tool_args}", "[Tool Call]", "yellow")
        
        if tool_name in AVAILABLE_TOOLS:
            tool_function = AVAILABLE_TOOLS[tool_name]
            try:
                return tool_function(**tool_args)
            except Exception as e:
                return {"error": f"Exception during tool execution: {e}"}
        else:
            return {"error": f"Tool '{tool_name}' not found."}

    def handle_command(self, command_line: str) -> bool:
        parts = command_line.strip().split(' ', 1)
        cmd = parts[0].lower()

        if cmd == "/help":
            help_text = """
[bold]Available Commands:[/bold]
  /help               - Show this help message
  /copy               - Copy the last context to the system clipboard
  /run                - Run the last generated code block
  /edit               - Edit the last generated code block in vim
  /model              - Cycle to the next model
  /ollama, /flash, /pro - Switch to a specific model
  /quit, /bye         - Exit the application
            """
            self._render_panel(help_text, "[Help]", "blue")
        
        elif cmd == "/copy":
            buffer_content = []
            buffer_content.append("--- [LAST GENERATED CODE] ---\n" + self.last_code)
            buffer_content.append("\n--- [LAST STDOUT] ---\n" + self.last_stdout)
            buffer_content.append("\n--- [LAST STDERR] ---\n" + self.last_stderr)
            
            recent_history = self.chat_history[-10:]
            history_str = "\n\n--- [RECENT HISTORY] ---\n"
            for turn in recent_history:
                history_str += f"[{turn['role']}]\n{turn.get('content', turn)}\n\n"
            buffer_content.append(history_str)

            full_buffer = "\n".join(buffer_content)

            if shutil.which("xclip"):
                try:
                    subprocess.run(
                        ["xclip", "-selection", "clipboard"],
                        input=full_buffer, text=True, check=True
                    )
                    self._render_panel("Context successfully copied to clipboard.", "[System]", "green")
                except Exception as e:
                    self._render_panel(f"Failed to copy to clipboard: {e}", "[System]", "red")
            else:
                output_path = "/tmp/vibe_coder_copy_buffer.txt"
                try:
                    with open(output_path, "w") as f: f.write(full_buffer)
                    self._render_panel(f"xclip not found. Context written to {output_path}", "[System]", "yellow")
                except Exception as e:
                    self._render_panel(f"Failed to write to {output_path}: {e}", "[System]", "red")

        elif cmd == "/run":
            if not self.last_code:
                self._render_panel("No code has been generated yet to run.", "[System]", "yellow")
            else:
                self._render_panel("Executing last generated code...", "[System]", "yellow")
                stdout, stderr = self.executor.run(self.last_code)
                self.last_stdout, self.last_stderr = stdout, stderr
                self.chat_history.append({"role": "tool", "tool_name": "code_executor", "content": json.dumps({"stdout": stdout, "stderr": stderr})})
                if stdout: self._render_panel(stdout, "[Execution Output]", "bold white")
                if stderr: self._render_panel(stderr, "[Execution Error]", "bold red")

        elif cmd == "/edit":
            if not self.last_code:
                self._render_panel("No code has been generated yet to edit.", "[System]", "yellow")
            else:
                with open(self.executor.script_path, "w") as f: f.write(self.last_code)
                try:
                    subprocess.run(["vim", self.executor.script_path], check=True)
                    with open(self.executor.script_path, "r") as f: self.last_code = f.read()
                    self._render_panel("Code updated from editor. Use /run to execute.", "[System]", "green")
                except Exception as e:
                     self._render_panel(f"Failed to open vim: {e}", "[System Error]", "red")

        elif cmd == "/model":
            self.model_index = (self.model_index + 1) % len(AVAILABLE_MODELS)
            self._render_panel(f"Model switched to {AVAILABLE_MODELS[self.model_index]['name']}", "[System]", "green")

        elif cmd in ["/ollama", "/flash", "/pro"]:
            target = cmd[1:]
            if target == "ollama": self.model_index = 0
            elif target == "flash": self.model_index = 1
            elif target == "pro": self.model_index = 2
            self._render_panel(f"Model switched to {AVAILABLE_MODELS[self.model_index]['name']}", "[System]", "green")

        elif cmd in ["/quit", "/bye"]:
            return False
        else:
            self._render_panel(f"Unknown command: {cmd}", "[System]", "red")
        
        return True

    def process_prompt(self, prompt: str):
        self._render_panel(prompt, "[User Prompt]", "blue")
        self.chat_history.append({"role": "user", "content": prompt})

        max_turns = 5
        for _ in range(max_turns):
            current_model = AVAILABLE_MODELS[self.model_index]
            
            full_response = ""
            try:
                with self.console.status("[bold green]Agent is thinking...[/bold green]"):
                    response_stream = self.llm_service.generate_stream(current_model, self.chat_history)
                    
                    # CORRECTED: Just print the streaming chunks directly
                    for chunk in response_stream:
                        self.console.print(chunk, end="")
                        full_response += chunk
                self.console.print() # Final newline after stream
            except Exception as e:
                self._render_panel(f"An error occurred during streaming: {e}", "[System Error]", "red")
                return

            try:
                response_json = json.loads(full_response)
                if "tool_call" in response_json:
                    tool_call = response_json["tool_call"]
                    # We still render the tool call for clarity
                    self._render_panel(json.dumps(response_json, indent=2), "[Tool Call]", "yellow")
                    self.chat_history.append({"role": "assistant", "content": full_response})
                    
                    tool_result = self._execute_tool_call(tool_call)
                    self._render_panel(json.dumps(tool_result, indent=2), "[Tool Result]", "yellow")
                    
                    self.chat_history.append({"role": "tool", "tool_name": tool_call.get("name"), "content": json.dumps(tool_result)})
                    continue 

            except (json.JSONDecodeError, TypeError, KeyError):
                self.chat_history.append({"role": "assistant", "content": full_response})
                
                # The response was already printed. Now we just check for a code block
                # and re-render it with syntax highlighting.
                self.last_code = ""
                parts = full_response.split("```python")
                if len(parts) > 1:
                    code_part = parts[1].split("```")[0]
                    self.last_code = code_part.strip()
                    self._render_panel(Syntax(self.last_code, "python", theme="monakai", line_numbers=True), "[Generated Code]", "magenta")
                
                break
        else:
            self._render_panel("Agent reached maximum turns.", "[System Error]", "red")

    def run(self):
        """The main loop for the command-line interface."""
        self.console.print(Panel("--- Vibe Coder Agent ---", style="bold blue"))
        self.console.print(Panel(f"Starting with model: {AVAILABLE_MODELS[self.model_index]['name']}. Use /help for commands.", style="green"))

        while True:
            try:
                prompt = Prompt.ask("[bold]>[/bold]")
                
                if prompt.startswith("/"):
                    if not self.handle_command(prompt):
                        break
                else:
                    self.process_prompt(prompt)

            except KeyboardInterrupt:
                self.console.print("\nExiting.")
                break
            except Exception as e:
                self.console.print(f"[bold red]An unexpected error occurred: {e}[/bold red]")

def main():
    """Run the CLI application."""
    load_dotenv()
    cli = AgentCLI()
    cli.run()

if __name__ == "__main__":
    main()


