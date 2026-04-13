"""
AI Council — History Manager
Saves, loads, lists, and deletes conversation history as JSON files.
"""

import os
import json
import time
from datetime import datetime
from utils.config import CONVERSATIONS_DIR


def _ensure_dir():
    """Ensure the conversations directory exists."""
    os.makedirs(CONVERSATIONS_DIR, exist_ok=True)


def create_conversation(question: str) -> dict:
    """Create a new conversation with an initial user message."""
    _ensure_dir()
    
    conv_id = f"conv_{int(time.time())}"
    # Create a short title from the question
    title = question[:60].strip()
    if len(question) > 60:
        title += "..."
    
    conversation = {
        "id": conv_id,
        "title": title,
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat(),
        "messages": [
            {
                "role": "user",
                "content": question,
                "timestamp": datetime.now().isoformat(),
            }
        ],
        "votes": {},
    }
    
    _save_conversation(conversation)
    return conversation


def add_response(conv_id: str, model: str, content: str, metrics: dict = None):
    """Add a model response to an existing conversation."""
    conv = load_conversation(conv_id)
    if conv is None:
        return None
    
    conv["messages"].append({
        "role": "assistant",
        "model": model,
        "content": content,
        "metrics": metrics or {},
        "timestamp": datetime.now().isoformat(),
    })
    conv["updated_at"] = datetime.now().isoformat()
    
    _save_conversation(conv)
    return conv


def add_user_message(conv_id: str, content: str):
    """Add a follow-up user message to an existing conversation."""
    conv = load_conversation(conv_id)
    if conv is None:
        return None
    
    conv["messages"].append({
        "role": "user",
        "content": content,
        "timestamp": datetime.now().isoformat(),
    })
    conv["updated_at"] = datetime.now().isoformat()
    
    _save_conversation(conv)
    return conv


def add_vote(conv_id: str, model: str, message_index: int = None):
    """Record the user's vote for the best model response."""
    conv = load_conversation(conv_id)
    if conv is None:
        return None
    
    vote_key = str(message_index) if message_index is not None else "latest"
    conv["votes"][vote_key] = model
    conv["updated_at"] = datetime.now().isoformat()
    
    _save_conversation(conv)
    return conv


def load_conversation(conv_id: str) -> dict | None:
    """Load a conversation by ID."""
    _ensure_dir()
    filepath = _get_filepath(conv_id)
    if not os.path.exists(filepath):
        return None
    
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return None


def list_conversations() -> list[dict]:
    """List all saved conversations (summary only: id, title, created_at, message count)."""
    _ensure_dir()
    conversations = []
    
    for filename in os.listdir(CONVERSATIONS_DIR):
        if not filename.endswith(".json"):
            continue
        
        filepath = os.path.join(CONVERSATIONS_DIR, filename)
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                conv = json.load(f)
                conversations.append({
                    "id": conv.get("id", ""),
                    "title": conv.get("title", "Untitled"),
                    "created_at": conv.get("created_at", ""),
                    "updated_at": conv.get("updated_at", ""),
                    "message_count": len(conv.get("messages", [])),
                })
        except (json.JSONDecodeError, IOError):
            continue
    
    # Sort by most recent first
    conversations.sort(key=lambda c: c.get("updated_at", ""), reverse=True)
    return conversations


def delete_conversation(conv_id: str) -> bool:
    """Delete a conversation by ID."""
    filepath = _get_filepath(conv_id)
    if os.path.exists(filepath):
        os.remove(filepath)
        return True
    return False


def get_chat_history_text(conv_id: str, max_messages: int = 6) -> str:
    """Get the last N messages as a formatted string for prompt injection."""
    conv = load_conversation(conv_id)
    if conv is None:
        return ""
    
    messages = conv.get("messages", [])
    recent = messages[-max_messages:] if len(messages) > max_messages else messages
    
    history_parts = []
    for msg in recent:
        role = msg.get("role", "unknown")
        if role == "user":
            history_parts.append(f"User: {msg['content']}")
        elif role == "assistant":
            model = msg.get("model", "AI")
            history_parts.append(f"{model}: {msg['content'][:500]}")
    
    return "\n".join(history_parts)


def export_conversation(conv_id: str, format: str = "json") -> str | None:
    """Export a conversation as JSON or plain text."""
    conv = load_conversation(conv_id)
    if conv is None:
        return None
    
    if format == "json":
        return json.dumps(conv, indent=2, ensure_ascii=False)
    elif format == "text":
        lines = [f"# {conv.get('title', 'Conversation')}", f"Date: {conv.get('created_at', '')}", ""]
        for msg in conv.get("messages", []):
            role = msg.get("role", "unknown").upper()
            model = f" ({msg.get('model', '')})" if msg.get("model") else ""
            lines.append(f"[{role}{model}]")
            lines.append(msg.get("content", ""))
            lines.append("")
        return "\n".join(lines)
    
    return None


def _save_conversation(conv: dict):
    """Save a conversation to disk."""
    _ensure_dir()
    filepath = _get_filepath(conv["id"])
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(conv, f, indent=2, ensure_ascii=False)


def _get_filepath(conv_id: str) -> str:
    """Get the file path for a conversation."""
    return os.path.join(CONVERSATIONS_DIR, f"{conv_id}.json")
