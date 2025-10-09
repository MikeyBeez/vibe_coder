# ~/vibe_coder/app/llm_connectors.py

import os
import json
from typing import List, Dict, Iterator
import google.generativeai as genai
import ollama

class LLMService:
    """
    A unified service to handle communication with multiple LLM providers.
    Supports both blocking and streaming generation.
    """
    def __init__(self):
        """Initializes the clients for all supported LLM providers."""
        try:
            gemini_api_key = os.getenv("GEMINI_API_KEY")
            if not gemini_api_key:
                raise ValueError("GEMINI_API_KEY environment variable not set.")
            genai.configure(api_key=gemini_api_key)
            self.gemini_configured = True
        except Exception as e:
            print(f"Warning: Could not configure Gemini client. Error: {e}")
            self.gemini_configured = False

        try:
            self.ollama_client = ollama.Client()
            self.ollama_client.list() 
            self.ollama_configured = True
        except Exception as e:
            print(f"Warning: Could not connect to Ollama server. Error: {e}")
            self.ollama_configured = False
            
    def generate_stream(self, model_config: dict, chat_history: List[Dict[str, str]]) -> Iterator[str]:
        """
        Generates a response from the specified model as a stream of text chunks.

        Args:
            model_config: A dictionary defining the model to use.
            chat_history: The full conversation history.

        Yields:
            A string chunk of the response as it is generated.
        """
        model_type = model_config.get("type")
        model_id = model_config.get("model_id")

        if model_type == "gemini":
            if not self.gemini_configured:
                yield "# Agent Error: Gemini client is not configured."
                return
            yield from self._call_gemini_stream(model_id, chat_history)
        
        elif model_type == "ollama":
            if not self.ollama_configured:
                yield "# Agent Error: Could not connect to Ollama server."
                return
            yield from self._call_ollama_stream(model_id, chat_history)
        
        else:
            yield f"# Agent Error: Unknown model type '{model_type}'."

    def _format_gemini_history(self, chat_history: List[Dict[str, str]]):
        """Formats chat history for the Gemini API."""
        gemini_history = []
        system_instruction = ""
        for msg in chat_history:
            role = msg['role']
            content = msg.get('content', '')

            if role == 'system':
                system_instruction = content
                continue
            
            api_role = 'model' if role == 'assistant' else role
            
            if role == 'tool':
                tool_output_json = json.loads(content)
                function_response = genai.types.FunctionResponse(
                    name=msg.get('tool_name', 'unknown_tool'),
                    response=tool_output_json
                )
                gemini_history.append({'role': 'tool', 'parts': [function_response]})
            elif role == 'assistant' and 'tool_call' in content:
                tool_call_json = json.loads(content)
                function_call = genai.types.FunctionCall(
                    name=tool_call_json['tool_call']['name'],
                    args=tool_call_json['tool_call']['arguments']
                )
                gemini_history.append({'role': 'model', 'parts': [function_call]})
            else:
                gemini_history.append({'role': api_role, 'parts': [content]})
        
        return gemini_history, system_instruction

    def _call_gemini_stream(self, model_id: str, chat_history: List[Dict[str, str]]) -> Iterator[str]:
        """Calls the Gemini API with streaming enabled."""
        try:
            gemini_history, system_instruction = self._format_gemini_history(chat_history)
            model = genai.GenerativeModel(model_id, system_instruction=system_instruction)
            response_stream = model.generate_content(gemini_history, stream=True)
            for chunk in response_stream:
                yield chunk.text
        except Exception as e:
            yield f"# Agent Error: An exception occurred during the Gemini API call.\n# {e}"

    def _call_ollama_stream(self, model_id: str, chat_history: List[Dict[str, str]]) -> Iterator[str]:
        """Calls the Ollama API with streaming enabled."""
        try:
            response_stream = self.ollama_client.chat(
                model=model_id,
                messages=chat_history,
                stream=True
            )
            for chunk in response_stream:
                yield chunk['message']['content']
        except Exception as e:
            yield f"# Agent Error: An exception occurred during the Ollama API call.\n# {e}"


