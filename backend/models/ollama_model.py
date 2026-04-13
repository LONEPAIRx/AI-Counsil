"""
AI Council — Ollama Model Connection
Connects to locally running Ollama via LangChain ChatOllama.
Supports streaming and multiple local models.
"""

import httpx
from langchain_ollama import ChatOllama
from utils.config import OLLAMA_BASE_URL, OLLAMA_DEFAULT_MODEL


def get_ollama_model(model_name: str = None, streaming: bool = False) -> ChatOllama:
    """Create a ChatOllama instance for the given model.
    Optimized for Windows GPU offloading of larger models.
    """
    return ChatOllama(
        model=model_name or OLLAMA_DEFAULT_MODEL,
        base_url=OLLAMA_BASE_URL,
        streaming=streaming,
        temperature=0.7,
        # Hardware acceleration tweaks
        num_gpu=35,       # Forces layers to GPU (typical for 20B on 12GB VRAM)
        num_ctx=2048,     # Reduces VRAM usage for context cache
        keep_alive="10m", # Keeps model in VRAM for 10 minutes
    )


async def list_ollama_models() -> list[dict]:
    """List all locally installed Ollama models by calling the Ollama API."""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=5.0)
            if response.status_code == 200:
                data = response.json()
                models = []
                for model in data.get("models", []):
                    models.append({
                        "name": model.get("name", "unknown"),
                        "size": model.get("size", 0),
                        "modified_at": model.get("modified_at", ""),
                    })
                return models
            return []
    except Exception:
        return []


async def check_ollama_health() -> bool:
    """Check if Ollama is running and reachable."""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=3.0)
            return response.status_code == 200
    except Exception:
        return False
