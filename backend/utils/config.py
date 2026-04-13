"""
AI Council — Application Configuration
Central configuration constants loaded from environment variables.
"""

import os
from dotenv import load_dotenv

load_dotenv()

# --- API Keys ---
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")

# --- Ollama ---
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_DEFAULT_MODEL = os.getenv("OLLAMA_DEFAULT_MODEL", "gpt-oss:20b")

# --- App ---
BACKEND_PORT = int(os.getenv("BACKEND_PORT", "8000"))
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:3000,http://localhost:5500,http://127.0.0.1:5500").split(",")

# --- History ---
CONVERSATIONS_DIR = os.getenv("CONVERSATIONS_DIR", os.path.join(os.path.dirname(os.path.dirname(__file__)), "memory", "conversations"))

# --- ChromaDB ---
CHROMA_DB_DIR = os.getenv("CHROMA_DB_DIR", os.path.join(os.path.dirname(os.path.dirname(__file__)), "vectordb", "chroma_store"))

# --- Model Pricing (per 1M tokens) ---
MODEL_PRICING = {
    "gpt4": {
        "input": 0.15,   # $0.15 per 1M input tokens (GPT-4o-mini)
        "output": 0.60,  # $0.60 per 1M output tokens
    },
    "gemini": {
        "input": 0.075,  # $0.075 per 1M input tokens (Gemini 1.5 Flash)
        "output": 0.30,  # $0.30 per 1M output tokens
    },
    "ollama": {
        "input": 0.00,
        "output": 0.00,
    },
}

# --- Defaults ---
MAX_HISTORY_MESSAGES = 6  # Number of past messages to include as context
CHROMA_CHUNK_SIZE = 500
CHROMA_CHUNK_OVERLAP = 50
CHROMA_TOP_K = 5
