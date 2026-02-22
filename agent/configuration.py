"""Configuration module for the SQL agent."""
import os
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

# Load environment variables
load_dotenv()

# Set OpenAI API Key (loaded from .env)
os.environ["OPENAI_API_KEY"] = os.getenv("OPENAI_API_KEY", "")

# Database configuration
DB_URL = "https://storage.googleapis.com/benchmarks-artifacts/chinook/Chinook.db"
DB_LOCAL_PATH = "Chinook.db"
DB_URI = f"sqlite:///{DB_LOCAL_PATH}"

# Model configuration
MODEL_NAME = "gpt-5.2"

# Agent configuration
TOP_K_RESULTS = 5
THREAD_ID = "1"

# Initialize the chat model
model = init_chat_model(MODEL_NAME)
