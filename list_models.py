# ~/vibe_coder/list_models.py
import os
import google.generativeai as genai
from dotenv import load_dotenv

# Load the environment variables from .env file
load_dotenv()

# Configure the API key
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    print("Error: GEMINI_API_KEY not found in .env file.")
else:
    genai.configure(api_key=api_key)

    print("--- Available Models for 'generateContent' ---")
    for m in genai.list_models():
        # We only care about models that support the method our agent uses
        if 'generateContent' in m.supported_generation_methods:
            print(m.name)
