"""
AI Council — Battle Chain
Runs all enabled models in parallel using asyncio.gather.
"""

import asyncio
import time
from langchain_core.messages import HumanMessage, SystemMessage
from models.model_registry import get_model
from chains.prompt_templates import BATTLE_PROMPT
from metrics.token_tracker import TokenTracker


async def run_single_model(model_name: str, question: str, chat_history: str = "",
                           system_prompt: str = None, ollama_model: str = None) -> dict:
    """Run a single model and return its response with metrics."""
    tracker = TokenTracker(model_name)
    tracker.start()
    
    try:
        model = get_model(model_name, streaming=False, ollama_model=ollama_model)
        
        # Build the prompt
        formatted_prompt = BATTLE_PROMPT.format(
            chat_history=chat_history or "No previous conversation.",
            question=question,
        )
        
        messages = []
        if system_prompt:
            messages.append(SystemMessage(content=system_prompt))
        messages.append(HumanMessage(content=formatted_prompt))
        
        # Invoke the model
        response = await model.ainvoke(messages)
        
        tracker.stop(
            input_text=formatted_prompt,
            output_text=response.content,
            response_metadata=getattr(response, "response_metadata", {}),
        )
        
        return {
            "model": model_name,
            "response": response.content,
            "metrics": tracker.get_metrics(),
            "error": None,
        }
    except Exception as e:
        tracker.stop_with_error()
        return {
            "model": model_name,
            "response": None,
            "metrics": tracker.get_metrics(),
            "error": str(e),
        }


async def run_battle(question: str, enabled_models: list[str],
                     chat_history: str = "", system_prompt: str = None,
                     ollama_model: str = None) -> list[dict]:
    """Run all enabled models in parallel and return their responses.
    
    Args:
        question: The user's question
        enabled_models: List of model names to run (e.g., ['gpt4', 'gemini', 'ollama'])
        chat_history: Formatted chat history string
        system_prompt: Optional system prompt
        ollama_model: Specific Ollama model name
    
    Returns:
        List of response dicts with model name, response text, metrics, and errors
    """
    tasks = [
        run_single_model(
            model_name=model,
            question=question,
            chat_history=chat_history,
            system_prompt=system_prompt,
            ollama_model=ollama_model,
        )
        for model in enabled_models
    ]
    
    results = await asyncio.gather(*tasks, return_exceptions=True)
    
    # Handle any exceptions that weren't caught
    processed = []
    for i, result in enumerate(results):
        if isinstance(result, Exception):
            processed.append({
                "model": enabled_models[i],
                "response": None,
                "metrics": {},
                "error": str(result),
            })
        else:
            processed.append(result)
    
    return processed
