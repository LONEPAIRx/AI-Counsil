"""
AI Council — FastAPI Backend
Main application entry point with all API routes.

Run with: uvicorn main:app --reload --port 8000
API docs: http://localhost:8000/docs
"""

import os
import sys
import json
import shutil
import tempfile
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, UploadFile, File, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from sse_starlette.sse import EventSourceResponse

# Add backend dir to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils.config import CORS_ORIGINS, BACKEND_PORT
from models.model_registry import get_available_models, MODEL_INFO
from models.ollama_model import list_ollama_models, check_ollama_health
from chains.battle_chain import run_battle, run_single_model
from chains.judge_chain import judge_responses
from chains.rag_chain import run_rag_battle
from chains.prompt_templates import USER_TEMPLATES
from memory.history_manager import (
    create_conversation, add_response, add_user_message, add_vote,
    load_conversation, list_conversations, delete_conversation,
    get_chat_history_text, export_conversation,
)
from vectordb.chroma_manager import add_document, list_documents, delete_document, get_document_count
from metrics.system_metrics import get_system_metrics
from utils.streaming import stream_battle

# --- Logging ---
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ai_council")


# --- Lifespan (Startup / Shutdown) ---
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events."""
    # Startup
    logger.info("🧠 AI Council starting up...")
    
    # Check Ollama health (warn but don't crash)
    ollama_ok = await check_ollama_health()
    if ollama_ok:
        logger.info("✅ Ollama is running and reachable")
    else:
        logger.warning("⚠️  Ollama is not reachable at localhost:11434 — local models will be unavailable")
    
    yield
    
    # Shutdown
    logger.info("🧠 AI Council shutting down...")


# --- App Init ---
app = FastAPI(
    title="AI Council",
    description="Multi-model AI comparison platform with battle mode, RAG, and system metrics.",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS + ["*"],  # Allow all for development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==================== Request Models ====================

class AskRequest(BaseModel):
    question: str
    enabled_models: list[str] = ["gpt4", "gemini", "ollama"]
    conversation_id: str | None = None
    system_prompt: str | None = None
    ollama_model: str | None = None

class SingleAskRequest(BaseModel):
    model: str
    question: str
    conversation_id: str | None = None
    system_prompt: str | None = None
    ollama_model: str | None = None

class JudgeRequest(BaseModel):
    question: str
    gpt4_response: str | None = ""
    gemini_response: str | None = ""
    ollama_response: str | None = ""

class VoteRequest(BaseModel):
    conversation_id: str
    model: str
    message_index: int | None = None

class RagAskRequest(BaseModel):
    question: str
    enabled_models: list[str] = ["gpt4", "gemini", "ollama"]
    conversation_id: str | None = None
    ollama_model: str | None = None


# ==================== Health ====================

@app.get("/health")
async def health_check():
    """Simple health check endpoint."""
    return {"status": "ok", "service": "ai-council"}


# ==================== Models ====================

@app.get("/models")
async def get_models():
    """List available models and their status."""
    models = await get_available_models()
    return {"models": models}


@app.get("/models/ollama/list")
async def get_ollama_models():
    """List locally installed Ollama models."""
    models = await list_ollama_models()
    return {"models": models}


@app.get("/models/info/{model_name}")
async def get_model_info(model_name: str):
    """Get detailed info about a specific model."""
    info = MODEL_INFO.get(model_name)
    if not info:
        raise HTTPException(status_code=404, detail=f"Unknown model: {model_name}")
    return info


# ==================== Ask (Battle Mode — Non-Streaming) ====================

@app.post("/ask")
async def ask_battle(request: AskRequest):
    """Ask all enabled models in parallel (non-streaming response)."""
    # Get chat history if continuing a conversation
    chat_history = ""
    conv_id = request.conversation_id
    
    if conv_id:
        chat_history = get_chat_history_text(conv_id)
        add_user_message(conv_id, request.question)
    else:
        conv = create_conversation(request.question)
        conv_id = conv["id"]
    
    # Run all models in parallel
    results = await run_battle(
        question=request.question,
        enabled_models=request.enabled_models,
        chat_history=chat_history,
        system_prompt=request.system_prompt,
        ollama_model=request.ollama_model,
    )
    
    # Save responses to history
    for result in results:
        if result.get("response"):
            add_response(conv_id, result["model"], result["response"], result.get("metrics"))
    
    return {
        "conversation_id": conv_id,
        "results": results,
    }


# ==================== Ask (Single Model) ====================

@app.post("/ask/single")
async def ask_single(request: SingleAskRequest):
    """Ask a single specific model."""
    chat_history = ""
    conv_id = request.conversation_id
    
    if conv_id:
        chat_history = get_chat_history_text(conv_id)
    
    result = await run_single_model(
        model_name=request.model,
        question=request.question,
        chat_history=chat_history,
        system_prompt=request.system_prompt,
        ollama_model=request.ollama_model,
    )
    
    return result


# ==================== Ask (Streaming via SSE) ====================

@app.get("/ask/stream")
async def ask_stream(
    question: str = Query(...),
    models: str = Query("gpt4,gemini,ollama"),
    conversation_id: str = Query(None),
    system_prompt: str = Query(None),
    ollama_model: str = Query(None),
):
    """Stream responses from all enabled models via Server-Sent Events."""
    enabled_models = [m.strip() for m in models.split(",") if m.strip()]
    
    chat_history = ""
    conv_id = conversation_id
    
    if conv_id:
        chat_history = get_chat_history_text(conv_id)
        # Fix: Save follow-up user question to history
        add_user_message(conv_id, question)
    else:
        conv = create_conversation(question)
        conv_id = conv["id"]
    
    async def event_generator():
        # Track full responses and metrics for each model to save later
        final_responses = {}
        final_metrics = {}

        # Send conversation ID as first event
        yield {
            "event": "init",
            "data": json.dumps({"conversation_id": conv_id}),
        }
        
        # Stream from all models
        async for event_data in stream_battle(
            question=question,
            enabled_models=enabled_models,
            chat_history=chat_history,
            system_prompt=system_prompt,
            ollama_model=ollama_model,
        ):
            # Parse token event data
            try:
                data = json.loads(event_data)
                model = data.get("model")
                token = data.get("token")
                metrics = data.get("metrics")

                if model:
                    if model not in final_responses:
                        final_responses[model] = ""
                    
                    if token:
                        final_responses[model] += token
                    
                    if metrics:
                        final_metrics[model] = metrics

            except Exception as e:
                logger.error(f"Error parsing streaming token: {e}")

            yield {
                "event": "token",
                "data": event_data,
            }
        
        # PERSISTENCE: Save all collected responses to history at end of stream
        for model, content in final_responses.items():
            if content:
                add_response(conv_id, model, content, final_metrics.get(model))

        # Send completion event
        yield {
            "event": "complete",
            "data": json.dumps({"conversation_id": conv_id}),
        }
    
    return EventSourceResponse(event_generator())


# ==================== Judge ====================

@app.post("/judge")
async def judge(request: JudgeRequest):
    """Get AI judge scores for 3 model responses."""
    result = await judge_responses(
        question=request.question,
        gpt4_response=request.gpt4_response or "",
        gemini_response=request.gemini_response or "",
        ollama_response=request.ollama_response or "",
    )
    return result


# ==================== Document Mode (RAG) ====================

@app.post("/documents/upload")
async def upload_document(file: UploadFile = File(...)):
    """Upload a PDF or text file to ChromaDB for RAG."""
    # Validate file type
    allowed_extensions = [".pdf", ".txt", ".md", ".csv"]
    file_ext = os.path.splitext(file.filename)[1].lower()
    if file_ext not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type: {file_ext}. Allowed: {', '.join(allowed_extensions)}"
        )
    
    # Save to temp file
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=file_ext) as tmp:
            content = await file.read()
            tmp.write(content)
            tmp_path = tmp.name
        
        # Ingest into ChromaDB
        result = add_document(tmp_path, file.filename)
        
        return result
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
    finally:
        # Cleanup temp file
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)


@app.get("/documents/list")
async def get_documents():
    """List all documents stored in ChromaDB."""
    docs = list_documents()
    return {"documents": docs, "total_chunks": get_document_count()}


@app.delete("/documents/{doc_id}")
async def remove_document(doc_id: str):
    """Remove a document and all its chunks from ChromaDB."""
    success = delete_document(doc_id)
    if not success:
        raise HTTPException(status_code=404, detail=f"Document not found: {doc_id}")
    return {"status": "deleted", "doc_id": doc_id}


@app.post("/ask/rag")
async def ask_rag(request: RagAskRequest):
    """Ask all models in Document Mode (using RAG with ChromaDB)."""
    chat_history = ""
    conv_id = request.conversation_id
    
    if conv_id:
        chat_history = get_chat_history_text(conv_id)
    
    result = await run_rag_battle(
        question=request.question,
        enabled_models=request.enabled_models,
        chat_history=chat_history,
        ollama_model=request.ollama_model,
    )
    
    return result


# ==================== History ====================

@app.get("/history")
async def get_history():
    """List all saved conversations."""
    conversations = list_conversations()
    return {"conversations": conversations}


@app.get("/history/{conv_id}")
async def get_conversation(conv_id: str):
    """Get a specific conversation by ID."""
    conv = load_conversation(conv_id)
    if conv is None:
        raise HTTPException(status_code=404, detail=f"Conversation not found: {conv_id}")
    return conv


@app.delete("/history/{conv_id}")
async def remove_conversation(conv_id: str):
    """Delete a conversation."""
    success = delete_conversation(conv_id)
    if not success:
        raise HTTPException(status_code=404, detail=f"Conversation not found: {conv_id}")
    return {"status": "deleted", "id": conv_id}


@app.get("/history/{conv_id}/export")
async def export_conv(conv_id: str, format: str = Query("json")):
    """Export a conversation as JSON or plain text."""
    content = export_conversation(conv_id, format)
    if content is None:
        raise HTTPException(status_code=404, detail=f"Conversation not found: {conv_id}")
    return {"content": content, "format": format}


@app.post("/history/vote")
async def vote_response(request: VoteRequest):
    """Record a user vote for the best model response."""
    result = add_vote(request.conversation_id, request.model, request.message_index)
    if result is None:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return {"status": "voted", "model": request.model}


# ==================== System Metrics ====================

@app.get("/metrics/system")
async def system_metrics():
    """Get current system metrics (CPU, RAM, GPU, Disk). Polled every 2 seconds by frontend."""
    return get_system_metrics()


# ==================== Prompt Templates ====================

@app.get("/templates")
async def get_templates():
    """List all available prompt templates."""
    return {"templates": USER_TEMPLATES}


# ==================== Serve Frontend (for ngrok/remote sharing) ====================

# Resolve frontend path relative to backend directory
_FRONTEND_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "frontend")

if os.path.isdir(_FRONTEND_DIR):
    @app.get("/")
    async def serve_frontend_index():
        """Serve the frontend index.html at root — makes ngrok URLs load the full UI."""
        return FileResponse(os.path.join(_FRONTEND_DIR, "index.html"))

    # Mount static files (CSS, JS) — MUST be after all API routes
    app.mount("/css", StaticFiles(directory=os.path.join(_FRONTEND_DIR, "css")), name="css")
    app.mount("/js", StaticFiles(directory=os.path.join(_FRONTEND_DIR, "js")), name="js")
    logger.info(f"📁 Serving frontend from {os.path.abspath(_FRONTEND_DIR)}")
else:
    logger.warning(f"⚠️  Frontend directory not found at {_FRONTEND_DIR} — UI won't be served")


# ==================== Run ====================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=BACKEND_PORT, reload=True)
