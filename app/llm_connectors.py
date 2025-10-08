# ~/vibe_coder/app/llm_connectors.py

import os
import json
from typing import List, Dict
import google.generativeai as genai
import ollama

class LLMService:
    """
    A unified service to handle communication with multiple LLM providers.
    This service is stateful and expects a full chat history.
    """
    def __init__(self):
        """
        Initializes the clients for all supported LLM providers.
        """
        try:
            gemini_api_key = os.getenv("GEMINI_API_KEY")
            if not gemini_api_key:
                raise ValueError("GEMINI_API_KEY environment variable not set.")
            genai.configure(api_key=gemini_api_key)
        except Exception as e:
            print(f"Warning: Could not configure Gemini client. Error: {e}")
            self.gemini_configured = False
        else:
            self.gemini_configured = True

        try:
            self.ollama_client = ollama.Client()
            self.ollama_client.list() 
        except Exception as e:
            print(f"Warning: Could not connect to Ollama server. Error: {e}")
            self.ollama_configured = False
        else:
            self.ollama_configured = True
            
    def generate(self, model_config: dict, chat_history: List[Dict[str, str]]) -> str:
        """
        Generates a response from the specified model based on a chat history.

        Args:
            model_config: A dictionary defining the model to use.
            chat_history: A list of message dictionaries, e.g., [{'role': 'user', 'content': '...'}].

        Returns:
            The text response from the LLM.
        """
        model_type = model_config.get("type")
        model_id = model_config.get("model_id")

        if model_type == "gemini":
            if not self.gemini_configured:
                return "# Agent Error: Gemini client is not configured. Check API key."
            return self._call_gemini(model_id, chat_history)
        
        elif model_type == "ollama":
            if not self.ollama_configured:
                return "# Agent Error: Could not connect to Ollama server. Is it running?"
            return self._call_ollama(model_id, chat_history)
        
        else:
            return f"# Agent Error: Unknown model type '{model_type}' in configuration."

    def _call_gemini(self, model_id: str, chat_history: List[Dict[str, str]]) -> str:
        try:
            gemini_history = []
            system_instruction = ""
            for msg in chat_history:
                role = msg['role']
                content = msg['content']

                if role == 'system':
                    system_instruction = content
                    continue
                
                # Gemini API uses 'model' for the assistant's role
                api_role = 'model' if role == 'assistant' else role

                # Correctly format tool calls and results for Gemini
                if api_role == 'assistant' and 'tool_call' in content:
                    # The content is a stringified JSON, parse it
                    tool_call_json = json.loads(content)
                    # Gemini expects a specific 'function_call' structure
                    function_call = genai.types.FunctionCall(
                        name=tool_call_json['tool_call']['name'],
                        args=tool_call_json['tool_call']['arguments']
                    )
                    gemini_history.append({'role': api_role, 'parts': [function_call]})
                elif api_role == 'tool': # NEW: Handle the tool result role
                    # The content is a stringified JSON of the tool's output
                    tool_output_json = json.loads(content)
                    # Gemini expects a 'function_response' structure
                    function_response = genai.types.FunctionResponse(
                        name=msg.get('tool_name', 'unknown_tool'), # We'll need to add tool_name to the history
                        response=tool_output_json
                    )
                    gemini_history.append({'role': api_role, 'parts': [function_response]})
                else:
                    gemini_history.append({'role': api_role, 'parts': [content]})

            model = genai.GenerativeModel(model_id, system_instruction=system_instruction)
            response = model.generate_content(gemini_history)

            # Handle the case where Gemini wants to make a tool call
            if response.parts[0].function_call:
                fc = response.parts[0].function_call
                return json.dumps({
                    "tool_call": {
                        "name": fc.name,
                        "arguments": dict(fc.args)
                    }
                })
            else:
                return response.text
        except Exception as e:
            return f"# Agent Error: An exception occurred during the Gemini API call.\n# {e}"

    def _call_ollama(self, model_id: str, chat_history: List[Dict[str, str]]) -> str:
        try:
            response = self.ollama_client.chat(
                model=model_id,
                messages=chat_history
            )
            return response['message']['content']
        except Exception as e:
            return f"# Agent Error: An exception occurred during the Ollama API call.\n# {e}"


