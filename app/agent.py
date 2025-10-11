# ~/vibe_coder/app/agent.py

import json
import re

from .llm_connectors import LLMService
from .execution import CodeExecutor
from .tools import AVAILABLE_TOOLS, TOOL_DESCRIPTIONS

# --- Model Configuration ---
AVAILABLE_MODELS = [
    {"name": "Ollama (codellama)", "type": "ollama", "model_id": "codellama:latest"},
    {"name": "Gemini (Flash)", "type": "gemini", "model_id": "gemini-1.5-flash"},
    {"name": "Gemini (Pro)", "type": "gemini", "model_id": "gemini-1.5-pro"},
]

# --- System Prompt ---
SYSTEM_PROMPT_TEMPLATE = (
    "You are Bob, the Better Organized Brain, an expert Python software engineering agent. Your primary goal is to assist the user with software development tasks within the vibe_coder project. "
    "You MUST follow these rules:\n"
    "1.  **Analyze the Request:** Understand the user's goal.\n"
    "2.  **Tool Use:** If a tool is needed, respond with ONLY a JSON object containing the tool call. DO NOT include any other text. The JSON MUST be in the format: `{{\"tool_call\": {{\"name\": \"tool_name\", \"arguments\": {{\"arg1\": \"value1\"}}}}}}`. DO NOT GUESS. If you need to use a tool, you MUST respond with ONLY the JSON for the tool call.\n"
    "3.  **Final Answer:** If no tool is needed, or after receiving a tool result, formulate a final, natural-language answer for the user. If the answer includes code, it MUST be a single, complete, executable Python code block, preceded by a brief explanation. "
    "Here is an example of a perfect response format for a final answer with code:\n"
    "This is a brief explanation of the code that lists the current directory.\n\n"
    "```python\n"
    "import os\n"
    "print(os.getcwd())\n"
    "```\n\n"
    "{tool_descriptions}"
)


class Agent:
    """The core logic for the Vibe Coder agent."""

    def __init__(self, project_manager):
        self.llm_service = LLMService()
        self.executor = CodeExecutor()
        self.project_manager = project_manager # Store ProjectManager instance
        
        self.model_index = 0
        self.last_code = ""
        self.last_stdout = ""
        self.last_stderr = ""
        
        system_prompt = SYSTEM_PROMPT_TEMPLATE.format(tool_descriptions=TOOL_DESCRIPTIONS)
        self.chat_history = [{"role": "system", "content": system_prompt}]

    def get_current_model_name(self) -> str:
        """Returns the name of the currently active model."""
        return AVAILABLE_MODELS[self.model_index]['name']

    def cycle_model(self):
        """Cycles to the next available model."""
        self.model_index = (self.model_index + 1) % len(AVAILABLE_MODELS)

    def set_model_by_name(self, target_name: str):
        """Switches to a model by its short name (ollama, flash, pro)."""
        if target_name == "ollama": self.model_index = 0
        elif target_name == "flash": self.model_index = 1
        elif target_name == "pro": self.model_index = 2

    def _execute_tool_call(self, tool_call: dict):
        """Executes a tool call and returns the result."""
        tool_name = tool_call.get("name")
        tool_args = tool_call.get("arguments", {})
        
        if tool_name in AVAILABLE_TOOLS:
            tool_function = AVAILABLE_TOOLS[tool_name]
            try:
                return tool_function(**tool_args)
            except Exception as e:
                return {"error": f"Exception during tool execution: {e}"}
        else:
            return {"error": f"Tool '{tool_name}' not found."}

    def run_last_code(self):
        """Runs the last generated code block and returns the output."""
        if not self.last_code:
            return None, None # No code to run
        
        stdout, stderr = self.executor.run(self.last_code)
        self.last_stdout, self.last_stderr = stdout, stderr
        self.chat_history.append({
            "role": "tool", 
            "tool_name": "code_executor", 
            "content": json.dumps({"stdout": stdout, "stderr": stderr})
        })
        return stdout, stderr

    def process_protocol_instructions(self, protocol_content: str):
        """
        Processes protocol instructions (fuzzy notes), yielding events as they happen.
        The agent interprets the Markdown content to generate tool calls or responses.
        """
        # Append the protocol content to chat history, indicating it's an instruction for the agent
        self.chat_history.append({"role": "user", "content": f"PROTOCOL INSTRUCTIONS:\n{protocol_content}"})

        max_turns = 5
        for _ in range(max_turns):
            current_model = AVAILABLE_MODELS[self.model_index]
            
            # --- 1. Get LLM Response ---
            try:
                full_response = ""
                response_stream = self.llm_service.generate_stream(current_model, self.chat_history)
                for chunk in response_stream:
                    full_response += chunk
            except Exception as e:
                yield {"type": "error", "content": f"An error occurred during API call: {e}"}
                return

            # --- 2. Check for Tool Call ---
            tool_call_match = re.search(r'```json\n(.*?)\n```', full_response, re.DOTALL)
            if tool_call_match:
                try:
                    tool_call_json_str = tool_call_match.group(1)
                    response_json = json.loads(tool_call_json_str)
                    if "tool_call" in response_json:
                        tool_call = response_json["tool_call"]
                        yield {"type": "tool_call", "call": tool_call, "raw_response": full_response}
                        
                        self.chat_history.append({"role": "assistant", "content": full_response})
                        
                        # --- 3. Execute Tool ---
                        tool_result = self._execute_tool_call(tool_call)
                        yield {"type": "tool_result", "result": tool_result}
                        
                        self.chat_history.append({"role": "tool", "tool_name": tool_call.get("name"), "content": json.dumps(tool_result)})
                        continue # Go back to the LLM with the tool result
                except (json.JSONDecodeError, TypeError, KeyError) as e:
                    # If JSON parsing fails or tool_call key is missing, treat as final response
                    pass

            # --- 4. Handle Final Response ---
            self.chat_history.append({"role": "assistant", "content": full_response})
            
            # Parse for code
            code_match = re.search(r"```python\n(.*?)```", full_response, re.DOTALL)
            if code_match:
                self.last_code = code_match.group(1).strip()
                text_before = full_response[:code_match.start()].strip()
                yield {"type": "final_response", "text": text_before, "code": self.last_code}
            else:
                yield {"type": "final_response", "text": full_response, "code": None}
            break # End the loop
        else:
            yield {"type": "error", "content": "Agent reached maximum turns."}

    def process_prompt(self, prompt: str):
        """
        Processes a user prompt, yielding events as they happen.
        Events can be tool calls, tool results, or the final response.
        """
        self.chat_history.append({"role": "user", "content": prompt})

        max_turns = 5
        for _ in range(max_turns):
            current_model = AVAILABLE_MODELS[self.model_index]
            
            # --- 1. Get LLM Response ---
            try:
                full_response = ""
                response_stream = self.llm_service.generate_stream(current_model, self.chat_history)
                for chunk in response_stream:
                    full_response += chunk
            except Exception as e:
                yield {"type": "error", "content": f"An error occurred during API call: {e}"}
                return

            # --- 2. Check for Tool Call ---
            tool_call_match = re.search(r'```json\n(.*?)\n```', full_response, re.DOTALL)
            if tool_call_match:
                try:
                    tool_call_json_str = tool_call_match.group(1)
                    response_json = json.loads(tool_call_json_str)
                    if "tool_call" in response_json:
                        tool_call = response_json["tool_call"]
                        yield {"type": "tool_call", "call": tool_call, "raw_response": full_response}
                        
                        self.chat_history.append({"role": "assistant", "content": full_response})
                        
                        # --- 3. Execute Tool ---
                        tool_result = self._execute_tool_call(tool_call)
                        yield {"type": "tool_result", "result": tool_result}
                        
                        self.chat_history.append({"role": "tool", "tool_name": tool_call.get("name"), "content": json.dumps(tool_result)})
                        continue # Go back to the LLM with the tool result
                except (json.JSONDecodeError, TypeError, KeyError) as e:
                    # If JSON parsing fails or tool_call key is missing, treat as final response
                    pass

            # --- 4. Handle Final Response ---
            self.chat_history.append({"role": "assistant", "content": full_response})
            
            # Parse for code
            code_match = re.search(r"```python\n(.*?)```", full_response, re.DOTALL)
            if code_match:
                self.last_code = code_match.group(1).strip()
                text_before = full_response[:code_match.start()].strip()
                yield {"type": "final_response", "text": text_before, "code": self.last_code}
            else:
                yield {"type": "final_response", "text": full_response, "code": None}
            break # End the loop
        else:
            yield {"type": "error", "content": "Agent reached maximum turns."}
