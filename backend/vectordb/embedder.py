"""
AI Council — Embedder
Local sentence-transformer embedding function for ChromaDB.
Uses all-MiniLM-L6-v2 — free, runs locally, good quality.
"""

from langchain_community.embeddings import HuggingFaceEmbeddings

# Singleton instance to avoid reloading the model on every call
_embeddings_instance = None


def get_embeddings() -> HuggingFaceEmbeddings:
    """Get or create the sentence-transformer embeddings instance.
    
    Uses all-MiniLM-L6-v2 which is:
    - Free (no API calls)
    - Runs locally
    - Downloads ~90MB model on first use
    - Good quality for most RAG use cases
    """
    global _embeddings_instance
    
    if _embeddings_instance is None:
        _embeddings_instance = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2",
            model_kwargs={"device": "cpu"},
            encode_kwargs={"normalize_embeddings": True},
        )
    
    return _embeddings_instance
