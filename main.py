# ~/vibe_coder/main.py

from dotenv import load_dotenv
from app.cli import AgentCLI

def main():
    """
    Main entry point for the Vibe Coder application.
    Loads environment variables and starts the command-line interface.
    """
    load_dotenv()
    cli = AgentCLI()
    cli.run()

if __name__ == "__main__":
    main()