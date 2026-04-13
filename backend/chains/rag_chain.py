"""
AI Council — RAG Chain
Retrieval-Augmented Generation pipeline using ChromaDB for document mode.
"""

import asyncio
from langchain_core.messages import HumanMessage, SystemMessage
from models.model_registry import get_model
from chains.prompt_templates import RAG_PROMPT
from vectordb.chroma_manager import query_documents
from metrics.token_tracker import TokenTracker


async def run_rag_single_model(model_name: str, question: str, context: str,
                                chat_history: str = "", ollama_model: str = None) -> dict:
    """Run a single model with RAG context and return response with metrics."""
    tracker = TokenTracker(model_name)
    tracker.start()
    
    try:
        model = get_model(model_name, streaming=False, ollama_model=ollama_model)
        
        formatted_prompt = RAG_PROMPT.format(
            context=context,
            chat_history=chat_history or "No previous conversation.",
            question=question,
        )
        
        response = await model.ainvoke([HumanMessage(content=formatted_prompt)])
        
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


async def run_rag_battle(question: str, enabled_models: list[str],
                         chat_history: str = "", ollama_model: str = None) -> dict:
    """Run RAG pipeline: retrieve relevant docs, then ask all models.
    
    Returns:
        Dict with 'results' (model responses) and 'sources' (retrieved doc chunks)
    """
    # Step 1: Retrieve relevant document chunks
    retrieved = query_documents(question)
    
    if not retrieved["documents"]:
        return {
            "results": [{
                "model": m,
                "response": "No documents uploaded yet. Please upload documents to use Document Mode.",
                "metrics": {},
                "error": None,
            } for m in enabled_models],
            "sources": [],
        }
    
    # Step 2: Format context from retrieved chunks
    context_parts = []
    sources = []
    for i, (doc, metadata, distance) in enumerate(zip(
        retrieved["documents"], retrieved["metadatas"], retrieved["distances"]
    )):
        source_name = metadata.get("source", "Unknown")
        chunk_id = metadata.get("chunk_id", i)
        context_parts.append(f"[Source: {source_name}, Chunk {chunk_id}]\n{doc}")
        sources.append({
            "source": source_name,
            "chunk_id": chunk_id,
            "relevance_score": round(1 - distance, 3),  # Convert distance to similarity
            "preview": doc[:200] + "..." if len(doc) > 200 else doc,
        })
    
    context = "\n\n---\n\n".join(context_parts)
    
    # Step 3: Run all models with the context
    tasks = [
        run_rag_single_model(
            model_name=model,
            question=question,
            context=context,
            chat_history=chat_history,
            ollama_model=ollama_model,
        )
        for model in enabled_models
    ]
    
    results = await asyncio.gather(*tasks, return_exceptions=True)
    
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
    
    return {
        "results": processed,
        "sources": sources,
    }
