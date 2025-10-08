# ~/vibe_coder/app/llm_connectors.py

import os
import google.generativeai as genai

class GeminiConnector:
    """
    Handles all communication with the Google Gemini API.
    """
    def __init__(self):
        """
        Initializes the Gemini client.
        It expects the GEMINI_API_KEY to be set as an environment variable.
        """
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY environment variable not set.")
        
        genai.configure(api_key=api_key)
        # For the MVP, we'll use a specific model. This can be made configurable later.
        self.model = genai.GenerativeModel('gemini-2.5-flash')

    def generate_code(self, user_prompt: str) -> str:
        """
        Sends a prompt to the Gemini API and extracts the generated code.

        Args:
            user_prompt: The user's request for code.

        Returns:
            A string containing the generated Python code, or an empty string if
            no code block is found.
        """
        # A simple system prompt to guide the model's behavior.
        # We can make this more complex later using our protocol system.
        system_prompt = (
            "You are an expert Python coding agent. Your sole purpose is to "
            "generate clean, executable Python code based on the user's request. "
            "Do not add any explanations, introductory text, or concluding remarks. "
            "Respond ONLY with a single Python markdown code block."
        )

        full_prompt = f"{system_prompt}\n\nUser Request: {user_prompt}"

        try:
            response = self.model.generate_content(full_prompt)
            
            # Basic parsing to find the first Python code block.
            # This can be made more robust later.
            if response.text and "```python" in response.text:
                code = response.text.split("```python\n")[1].split("```")[0]
                return code.strip()
            else:
                # If no code block is found, return the raw text for debugging.
                return f"# Agent Error: No Python code block found in the response.\n# Raw response:\n# {response.text}"

        except Exception as e:
            print(f"An error occurred while calling the Gemini API: {e}")
            return f"# Agent Error: An exception occurred during API call.\n# {e}"



    

