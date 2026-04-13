"""
AI Council — Model Registry
Central registry mapping model names to their instances and metadata.
"""

from models.openai_model import get_openai_model, is_openai_configured
from models.gemini_model import get_gemini_model, is_gemini_configured
from models.ollama_model import get_ollama_model, check_ollama_health


# Model metadata for display in UI
MODEL_INFO = {
    "gpt4": {
        "display_name": "GPT-4o mini",
        "provider": "OpenAI",
        "context_length": 128000,
        "cost_input_per_1m": 0.15,
        "cost_output_per_1m": 0.60,
        "description": "OpenAI's efficient model. Fast, cheap, and very capable for most tasks.",
    },
    "gemini": {
        "display_name": "Gemini 1.5 Flash",
        "provider": "Google",
        "context_length": 1000000,
        "cost_input_per_1m": 0.075,
        "cost_output_per_1m": 0.30,
        "description": "Google's fastest multimodal model. Highly efficient and reliable.",
    },
    "ollama": {
        "display_name": "Ollama (Local)",
        "provider": "Local",
        "context_length": 8192,
        "cost_input_per_1m": 0.00,
        "cost_output_per_1m": 0.00,
        "description": "Locally running open-source model via Ollama. Free, private, and customizable.",
    },
}


def get_model(model_name: str, streaming: bool = False, ollama_model: str = None):
    """Get a LangChain model instance by name.
    
    Args:
        model_name: One of 'gpt4', 'gemini', 'ollama'
        streaming: Whether to enable streaming
        ollama_model: Specific Ollama model to use (e.g., 'llama3', 'mistral')
    
    Returns:
        A LangChain chat model instance
    """
    if model_name == "gpt4":
        return get_openai_model(streaming=streaming)
    elif model_name == "gemini":
        return get_gemini_model(streaming=streaming)
    elif model_name == "ollama":
        return get_ollama_model(model_name=ollama_model, streaming=streaming)
    else:
        raise ValueError(f"Unknown model: {model_name}")


async def get_available_models() -> dict:
    """Check which models are currently available and return their status."""
    ollama_healthy = await check_ollama_health()
    
    return {
        "gpt4": {
            **MODEL_INFO["gpt4"],
            "available": is_openai_configured(),
            "status": "ready" if is_openai_configured() else "no_api_key",
        },
        "gemini": {
            **MODEL_INFO["gemini"],
            "available": is_gemini_configured(),
            "status": "ready" if is_gemini_configured() else "no_api_key",
        },
        "ollama": {
            **MODEL_INFO["ollama"],
            "available": ollama_healthy,
            "status": "ready" if ollama_healthy else "offline",
        },
    }
