"""
AI Council — Model Test Script
Quick test to verify all 3 models respond correctly.
Run: python scripts/test_models.py
"""

import asyncio
import sys
import os
import time

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "backend"))

from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "backend", ".env"))

from models.ollama_model import check_ollama_health, get_ollama_model, list_ollama_models
from models.openai_model import get_openai_model, is_openai_configured
from models.gemini_model import get_gemini_model, is_gemini_configured
from langchain.schema import HumanMessage


TEST_QUESTION = "What is 2 + 2? Answer in one sentence."


async def test_ollama():
    print("\n--- Testing Ollama ---")
    healthy = await check_ollama_health()
    if not healthy:
        print("❌ Ollama is not running. Start it with: ollama serve")
        return
    
    models = await list_ollama_models()
    print(f"✅ Ollama is running. Available models: {[m['name'] for m in models]}")
    
    if models:
        model_name = models[0]["name"]
        print(f"   Testing with: {model_name}")
        model = get_ollama_model(model_name)
        start = time.time()
        response = await model.ainvoke([HumanMessage(content=TEST_QUESTION)])
        elapsed = time.time() - start
        print(f"✅ Response ({elapsed:.2f}s): {response.content[:200]}")


async def test_openai():
    print("\n--- Testing OpenAI GPT-4o ---")
    if not is_openai_configured():
        print("❌ OpenAI API key not configured. Set OPENAI_API_KEY in backend/.env")
        return
    
    model = get_openai_model()
    start = time.time()
    response = await model.ainvoke([HumanMessage(content=TEST_QUESTION)])
    elapsed = time.time() - start
    print(f"✅ Response ({elapsed:.2f}s): {response.content[:200]}")


async def test_gemini():
    print("\n--- Testing Google Gemini ---")
    if not is_gemini_configured():
        print("❌ Google API key not configured. Set GOOGLE_API_KEY in backend/.env")
        return
    
    model = get_gemini_model()
    start = time.time()
    response = await model.ainvoke([HumanMessage(content=TEST_QUESTION)])
    elapsed = time.time() - start
    print(f"✅ Response ({elapsed:.2f}s): {response.content[:200]}")


async def main():
    print("=" * 50)
    print("🧠 AI Council — Model Test")
    print("=" * 50)
    
    await test_ollama()
    await test_openai()
    await test_gemini()
    
    print("\n" + "=" * 50)
    print("✅ Test complete!")
    print("=" * 50)


if __name__ == "__main__":
    asyncio.run(main())
