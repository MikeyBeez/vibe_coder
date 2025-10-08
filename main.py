# ~/vibe_coder/main.py

import os
import subprocess
import json
import shutil
from dotenv import load_dotenv

from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, RichLog, Input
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
    "You are an expert Python coding agent. Your purpose is to be a helpful assistant. "
    "Your primary directive is to write and execute code to answer user requests. "
    "Follow these steps:\n"
    "1.  **Analyze the Request:** Understand the user's goal.\n"
    "2.  **Use Tools if Necessary:** Before writing any code, you MUST consider if you need information about the environment. "
    "If the user asks about files, directories, or system state, you MUST use the `list_project_files` tool to get accurate information. "
    "DO NOT guess file names or directory structures.\n"
    "3.  **Formulate a Plan:** After getting tool results, explain your plan to the user.\n"
    "4.  **Generate Code:** Provide the complete, executable Python code to accomplish the task within a single markdown code block.\n"
    "If you need to use a tool, respond with ONLY the JSON for the tool call.\n"
    "{tool_descriptions}"
)

class VibeCoderApp(App):
    """A Textual app for the Vibe Coder agent."""

    BINDINGS = [
        ("ctrl+r", "run_code", "Run Code"),
        ("ctrl+e", "edit_code", "Edit Code"),
        ("ctrl+s", "switch_model", "Switch Model"),
        ("ctrl+c", "quit", "Quit"),
    ]

    def compose(self) -> ComposeResult:
        yield Header()
        yield RichLog(id="log", auto_scroll=True, highlight=True)
        yield Input(placeholder="Enter your prompt or /command...")
        yield Footer()

    def on_mount(self) -> None:
        self.llm_service = LLMService()
        self.executor = CodeExecutor()
        
        self.model_index = 0
        self.current_model = AVAILABLE_MODELS[self.model_index]
        self.last_code = ""
        self.last_stdout = ""
        self.last_stderr = ""
        
        system_prompt = SYSTEM_PROMPT_TEMPLATE.format(tool_descriptions=TOOL_DESCRIPTIONS)
        self.chat_history = [{"role": "system", "content": system_prompt}]

        log = self.query_one(RichLog)
        log.write(Panel("--- Vibe Coder Agent ---", style="bold blue"))
        self.update_status()
        log.write(Panel("Enter your prompt, or /help for commands.", style="green"))
        self.query_one(Input).focus()

    def update_status(self) -> None:
        self.sub_title = f"Model: {self.current_model['name']}"

    def _render_panel(self, content, title, style):
        self.query_one(RichLog).write(Panel(content, title=title, style=style, border_style=style))

    def action_switch_model(self) -> None:
        self.model_index = (self.model_index + 1) % len(AVAILABLE_MODELS)
        self.current_model = AVAILABLE_MODELS[self.model_index]
        self.update_status()
        self._render_panel(f"Model switched to {self.current_model['name']}", "[System]", "green")

    def action_run_code(self) -> None:
        if not self.last_code:
            self._render_panel("No code has been generated yet to run.", "[System]", "yellow")
            return
        
        self._render_panel("Executing last generated code...", "[System]", "yellow")
        stdout, stderr = self.executor.run(self.last_code)
        
        self.last_stdout = stdout
        self.last_stderr = stderr
        
        self.chat_history.append({"role": "tool_result", "stdout": stdout, "stderr": stderr})
        
        if stdout: self._render_panel(stdout, "[Execution Output]", "bold white")
        if stderr: self._render_panel(stderr, "[Execution Error]", "bold red")
            
    def action_edit_code(self) -> None:
        if not self.last_code:
            self._render_panel("No code has been generated yet to edit.", "[System]", "yellow")
            return
        with open(self.executor.script_path, "w") as f: f.write(self.last_code)
        with self.suspend(): subprocess.run(["vim", self.executor.script_path])
        with open(self.executor.script_path, "r") as f: self.last_code = f.read()
        self._render_panel("Code updated from editor. Press Ctrl+R to run.", "[System]", "green")

    def handle_command(self, command_line: str) -> None:
        parts = command_line.strip().split(' ', 1)
        cmd = parts[0].lower()

        if cmd == "/help":
            help_text = """
[bold]Available Commands:[/bold]
  /help               - Show this help message
  /copy               - Copy the last context to the system clipboard
  /read               - Read and process a task from /tmp/vibe_coder_task.txt
  /ollama, /flash, /pro - Switch to a specific model
  /quit, /bye         - Exit the application

[bold]Hotkeys:[/bold]
  Ctrl+S              - Cycle to the next model
  Ctrl+R              - Run the last generated code block
  Ctrl+E              - Edit the last generated code block in vim
            """
            self._render_panel(help_text, "[Help]", "blue")
        
        # REVISED: /copy command with clipboard support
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

            # Check if xclip is available
            if shutil.which("xclip"):
                try:
                    subprocess.run(
                        ["xclip", "-selection", "clipboard"],
                        input=full_buffer,
                        text=True,
                        check=True
                    )
                    self._render_panel("Context successfully copied to clipboard.", "[System]", "green")
                except Exception as e:
                    self._render_panel(f"Failed to copy to clipboard: {e}", "[System]", "red")
            else:
                # Fallback to file if xclip is not found
                output_path = "/tmp/vibe_coder_copy_buffer.txt"
                try:
                    with open(output_path, "w") as f:
                        f.write(full_buffer)
                    self._render_panel(f"xclip not found. Context written to {output_path}", "[System]", "yellow")
                except Exception as e:
                    self._render_panel(f"Failed to write to {output_path}: {e}", "[System]", "red")

        elif cmd == "/read":
            self._render_panel("Attempting to read task from file...", "[System]", "yellow")
            tool_result = AVAILABLE_TOOLS["read_and_archive_task"]()
            if "error" in tool_result:
                self._render_panel(tool_result["error"], "[System Error]", "red")
            elif "content" in tool_result:
                self._render_panel(f"Task read and archived. Injecting content as new prompt.", "[System]", "green")
                self.call(self.process_prompt, tool_result["content"])

        elif cmd in ["/quit", "/bye"]: self.exit()
        elif cmd in ["/ollama", "/flash", "/pro"]:
            target_model_type = cmd[1:]
            if target_model_type == "ollama": self.model_index = 0
            elif target_model_type == "flash": self.model_index = 1
            elif target_model_type == "pro": self.model_index = 2
            self.current_model = AVAILABLE_MODELS[self.model_index]
            self.update_status()
            self._render_panel(f"Model switched to {self.current_model['name']}", "[System]", "green")
        else:
            self._render_panel(f"Unknown command: {cmd}", "[System]", "red")
            
    def _parse_and_render_response(self, response_text: str):
        self.last_code = ""
        log = self.query_one(RichLog)
        parts = response_text.split("```python")
        if parts[0].strip():
            log.write(Panel(Markdown(parts[0].strip()), title="[Agent Response]", style="cyan", border_style="cyan"))
        if len(parts) > 1:
            code_part = parts[1].split("```")[0]
            self.last_code = code_part.strip()
            log.write(Panel(Syntax(self.last_code, "python", theme="monakai", line_numbers=True), title="[Generated Code]", style="magenta", border_style="magenta"))

    def _execute_tool_call(self, tool_call: dict):
        tool_name = tool_call.get("name")
        tool_args = tool_call.get("arguments", {})
        self._render_panel(f"Executing tool '{tool_name}' with arguments: {tool_args}", "[Tool Call]", "yellow")
        if tool_name in AVAILABLE_TOOLS:
            tool_function = AVAILABLE_TOOLS[tool_name]
            try: return tool_function(**tool_args)
            except Exception as e: return {"error": f"Exception: {e}"}
        else: return {"error": f"Tool '{tool_name}' not found."}

    async def process_prompt(self, prompt: str) -> None:
        self._render_panel(prompt, "[User Prompt]", "blue")
        self.chat_history.append({"role": "user", "content": prompt})

        max_turns = 5
        for _ in range(max_turns):
            self._render_panel("Thinking...", "[Agent]", "yellow")
            self.screen.refresh()
            response_text = self.llm_service.generate(self.current_model, self.chat_history)
            
            try:
                response_json = json.loads(response_text)
                if "tool_call" in response_json:
                    tool_call = response_json["tool_call"]
                    self.chat_history.append({"role": "assistant", "content": response_text})
                    tool_result = self._execute_tool_call(tool_call)
                    self._render_panel(json.dumps(tool_result, indent=2), "[Tool Result]", "yellow")
                    self.chat_history.append({"role": "tool", "tool_name": tool_call.get("name"), "content": json.dumps(tool_result)})
                    continue 
            except (json.JSONDecodeError, TypeError, KeyError):
                self.chat_history.append({"role": "assistant", "content": response_text})
                self.rerender_history()
                break
        else:
            self._render_panel("Agent reached maximum turns.", "[System Error]", "red")

    def rerender_history(self):
        log = self.query_one(RichLog)
        log.clear()
        log.write(Panel("--- Vibe Coder Agent ---", style="bold blue"))
        log.write(Panel("Enter your prompt, or /help for commands.", style="green"))
        for turn in self.chat_history[1:]:
             if turn['role'] == 'user': self._render_panel(turn['content'], "[User Prompt]", "blue")
             elif turn['role'] == 'assistant':
                 try:
                    content_json = json.loads(turn['content'])
                    if 'tool_call' in content_json:
                        tool_name = content_json['tool_call'].get('name')
                        tool_args = content_json['tool_call'].get('arguments')
                        self._render_panel(f"Decided to call tool '{tool_name}' with args: {tool_args}", "[Tool Call]", "yellow")
                    else: self._parse_and_render_response(turn['content'])
                 except (json.JSONDecodeError, TypeError): self._parse_and_render_response(turn['content'])
             elif turn['role'] == 'tool': self._render_panel(turn['content'], f"[Tool Result: {turn.get('tool_name')}]", "yellow")

    async def on_input_submitted(self, message: Input.Submitted) -> None:
        prompt = message.value
        self.query_one(Input).clear()
        
        if prompt.startswith("/"):
            self._render_panel(prompt, "[Command]", "blue")
            self.handle_command(prompt)
            return
        
        await self.process_prompt(prompt)

def main():
    load_dotenv()
    app = VibeCoderApp()
    app.run()

if __name__ == "__main__":
    main()


