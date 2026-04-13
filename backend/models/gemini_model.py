"""
AI Council — Google Gemini Model Connection
Connects to Google Generative AI API via LangChain ChatGoogleGenerativeAI.
"""

from langchain_google_genai import ChatGoogleGenerativeAI
from utils.config import GOOGLE_API_KEY


def get_gemini_model(streaming: bool = False) -> ChatGoogleGenerativeAI:
    """Create a ChatGoogleGenerativeAI instance for Gemini (Free Tier)."""
    return ChatGoogleGenerativeAI(
        model="gemini-pro",
        google_api_key=GOOGLE_API_KEY,
        streaming=streaming,
        temperature=0.7,
        convert_system_message_to_human=True,
    )


def is_gemini_configured() -> bool:
    """Check if Google API key is set."""
    return bool(GOOGLE_API_KEY and GOOGLE_API_KEY != "AIza...")
