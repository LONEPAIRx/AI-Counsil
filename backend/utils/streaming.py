"""
AI Council — SSE Streaming Helper
Server-Sent Events streaming for real-time token delivery.
"""

import json
import asyncio
import time
from collections.abc import AsyncGenerator
from langchain_core.messages import HumanMessage, SystemMessage
from models.model_registry import get_model
from chains.prompt_templates import BATTLE_PROMPT
from metrics.token_tracker import TokenTracker


async def stream_single_model(model_name: str, question: str, chat_history: str = "",
                               system_prompt: str = None, ollama_model: str = None) -> AsyncGenerator[str, None]:
    """Stream responses from a single model as SSE events.
    
    Yields SSE-formatted strings:
        data: {"model": "gpt4", "token": "hello", "done": false}
        data: {"model": "gpt4", "token": "", "done": true, "metrics": {...}}
    """
    tracker = TokenTracker(model_name)
    tracker.start()
    
    try:
        model = get_model(model_name, streaming=True, ollama_model=ollama_model)
        
        formatted_prompt = BATTLE_PROMPT.format(
            chat_history=chat_history or "No previous conversation.",
            question=question,
        )
        
        messages = []
        if system_prompt:
            messages.append(SystemMessage(content=system_prompt))
        messages.append(HumanMessage(content=formatted_prompt))
        
        full_response = ""
        
        async for chunk in model.astream(messages):
            token = chunk.content
            if token:
                if not full_response:
                    tracker.mark_first_token()
                full_response += token
                yield json.dumps({
                    "model": model_name,
                    "token": token,
                    "done": False,
                })
        
        # Finished — send final event with metrics
        tracker.stop(
            input_text=formatted_prompt,
            output_text=full_response,
            response_metadata={},
        )
        
        yield json.dumps({
            "model": model_name,
            "token": "",
            "done": True,
            "full_response": full_response,
            "metrics": tracker.get_metrics(),
        })
    
    except Exception as e:
        tracker.stop_with_error()
        yield json.dumps({
            "model": model_name,
            "token": "",
            "done": True,
            "error": str(e),
            "metrics": tracker.get_metrics(),
        })


async def stream_battle(question: str, enabled_models: list[str],
                        chat_history: str = "", system_prompt: str = None,
                        ollama_model: str = None) -> AsyncGenerator[str, None]:
    """Stream responses from all enabled models simultaneously.
    
    Uses asyncio tasks to run all models in parallel, yielding tokens
    from whichever model produces them first.
    """
    queues = {model: asyncio.Queue() for model in enabled_models}
    completed = {model: False for model in enabled_models}
    
    async def producer(model_name: str):
        """Produce tokens from a model and put them in its queue."""
        async for event in stream_single_model(
            model_name, question, chat_history, system_prompt, ollama_model
        ):
            await queues[model_name].put(event)
        await queues[model_name].put(None)  # Signal completion
    
    # Start all producers as tasks
    tasks = [asyncio.create_task(producer(model)) for model in enabled_models]
    
    # Consume from all queues until all are done
    while not all(completed.values()):
        for model in enabled_models:
            if completed[model]:
                continue
            try:
                event = queues[model].get_nowait()
                if event is None:
                    completed[model] = True
                else:
                    yield event
            except asyncio.QueueEmpty:
                pass
        
        if not all(completed.values()):
            await asyncio.sleep(0.01)  # Small sleep to prevent busy-waiting
    
    # Ensure all tasks are done
    await asyncio.gather(*tasks, return_exceptions=True)
