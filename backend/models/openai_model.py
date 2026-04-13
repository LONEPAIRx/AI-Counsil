"""
AI Council — OpenAI GPT-4o Model Connection
Connects to OpenAI API via LangChain ChatOpenAI.
"""

from langchain_openai import ChatOpenAI
from utils.config import OPENAI_API_KEY


def get_openai_model(streaming: bool = False) -> ChatOpenAI:
    """Create a ChatOpenAI instance for GPT-4o-mini."""
    return ChatOpenAI(
        model="gpt-4o-mini",
        api_key=OPENAI_API_KEY,
        streaming=streaming,
        temperature=0.7,
    )


def get_openai_judge_model() -> ChatOpenAI:
    """Create a cheap ChatOpenAI instance (GPT-4o-mini) for judging."""
    return ChatOpenAI(
        model="gpt-4o-mini",
        api_key=OPENAI_API_KEY,
        streaming=False,
        temperature=0.3,
    )


def is_openai_configured() -> bool:
    """Check if OpenAI API key is set."""
    return bool(OPENAI_API_KEY and OPENAI_API_KEY != "sk-...")
