# ~/vibe_coder/main.py

import os
from dotenv import load_dotenv

# Import the classes we built
from app.llm_connectors import GeminiConnector
from app.execution import CodeExecutor

def main():
    """
    The main entry point for the Vibe Coder agent (MVP).
    This version uses a simple command-line loop.
    """
    print("--- Vibe Coder Agent (MVP) ---")
    print("Enter your prompt to generate and execute code. Type 'exit' to quit.")

    # Instantiate our connector and executor classes
    gemini = GeminiConnector()
    executor = CodeExecutor()

    while True:
        try:
            prompt = input("\n> ")
            if prompt.lower() == 'exit':
                break

            print("\n...Agent is thinking...")

            # 1. Get code from LLM
            generated_code = gemini.generate_code(prompt)
            print(f"\n--- Generated Code ---\n{generated_code}")

            # 2. Ask for confirmation to run
            confirmation = input("Execute this code? (y/n): ")
            if confirmation.lower() == 'y':
                print("\n--- Execution Output ---")
                stdout, stderr = executor.run(generated_code)
                if stdout:
                    print(stdout)
                if stderr:
                    # Print errors in a distinct way
                    print(f"--- ERROR ---\n{stderr}")

        except KeyboardInterrupt:
            print("\nExiting.")
            break
        except Exception as e:
            print(f"An unexpected error occurred: {e}")


if __name__ == "__main__":
    # Load environment variables from a .env file
    load_dotenv()
    main()


