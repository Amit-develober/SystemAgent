"""Application configuration."""

from pathlib import Path

from dotenv import load_dotenv


load_dotenv()

MODEL_NAME = "gemini-3.5-flash-lite"
WORKSPACE_DIR = Path(__file__).resolve().parent / "workspace"
LOG_FILE = Path(__file__).resolve().parent / "agent.log"
