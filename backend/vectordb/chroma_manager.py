"""
AI Council — ChromaDB Manager
Handles document ingestion, embedding, storage, querying, and deletion in ChromaDB.
"""

import os
import hashlib
from datetime import datetime
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from utils.config import CHROMA_DB_DIR, CHROMA_CHUNK_SIZE, CHROMA_CHUNK_OVERLAP, CHROMA_TOP_K

# Lazy imports — ChromaDB and embedder loaded only when needed
_collection = None


def _get_collection():
    """Get or create the ChromaDB collection (lazy initialization)."""
    global _collection
    if _collection is None:
        import chromadb
        from vectordb.embedder import get_embeddings
        
        os.makedirs(CHROMA_DB_DIR, exist_ok=True)
        
        client = chromadb.PersistentClient(path=CHROMA_DB_DIR)
        
        # Use the embedding function wrapper for ChromaDB
        embedding_fn = get_embeddings()
        
        _collection = client.get_or_create_collection(
            name="ai_council_docs",
            metadata={"hnsw:space": "cosine"},
        )
    return _collection


def _get_langchain_embeddings():
    """Get the LangChain embeddings instance."""
    from vectordb.embedder import get_embeddings
    return get_embeddings()


def add_document(file_path: str, original_filename: str) -> dict:
    """Ingest a document into ChromaDB.
    
    Steps:
    1. Load the document (PDF or text)
    2. Split into chunks
    3. Generate embeddings
    4. Store in ChromaDB
    
    Args:
        file_path: Path to the uploaded file on disk
        original_filename: Original name of the uploaded file
    
    Returns:
        Dict with document ID, chunk count, and status
    """
    collection = _get_collection()
    embeddings = _get_langchain_embeddings()
    
    # Generate a unique document ID
    doc_id = hashlib.md5(f"{original_filename}_{datetime.now().isoformat()}".encode()).hexdigest()[:12]
    
    # Load document
    if file_path.lower().endswith(".pdf"):
        loader = PyPDFLoader(file_path)
        pages = loader.load()
        full_text = "\n".join([page.page_content for page in pages])
    else:
        # Plain text file
        with open(file_path, "r", encoding="utf-8") as f:
            full_text = f.read()
    
    if not full_text.strip():
        return {"error": "Document is empty", "doc_id": doc_id, "chunks": 0}
    
    # Split into chunks
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHROMA_CHUNK_SIZE,
        chunk_overlap=CHROMA_CHUNK_OVERLAP,
        length_function=len,
    )
    chunks = splitter.split_text(full_text)
    
    if not chunks:
        return {"error": "No chunks generated", "doc_id": doc_id, "chunks": 0}
    
    # Generate embeddings
    chunk_embeddings = embeddings.embed_documents(chunks)
    
    # Store in ChromaDB
    ids = [f"{doc_id}_chunk_{i}" for i in range(len(chunks))]
    metadatas = [
        {
            "source": original_filename,
            "doc_id": doc_id,
            "chunk_id": i,
            "total_chunks": len(chunks),
            "added_at": datetime.now().isoformat(),
        }
        for i in range(len(chunks))
    ]
    
    collection.add(
        ids=ids,
        documents=chunks,
        embeddings=chunk_embeddings,
        metadatas=metadatas,
    )
    
    return {
        "doc_id": doc_id,
        "filename": original_filename,
        "chunks": len(chunks),
        "status": "success",
    }


def query_documents(question: str, top_k: int = None) -> dict:
    """Query ChromaDB for the most relevant document chunks.
    
    Args:
        question: The user's question
        top_k: Number of chunks to retrieve (default from config)
    
    Returns:
        Dict with documents, metadatas, and distances
    """
    collection = _get_collection()
    embeddings = _get_langchain_embeddings()
    
    if collection.count() == 0:
        return {"documents": [], "metadatas": [], "distances": []}
    
    # Embed the query
    query_embedding = embeddings.embed_query(question)
    
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k or CHROMA_TOP_K,
    )
    
    return {
        "documents": results["documents"][0] if results["documents"] else [],
        "metadatas": results["metadatas"][0] if results["metadatas"] else [],
        "distances": results["distances"][0] if results["distances"] else [],
    }


def list_documents() -> list[dict]:
    """List all unique documents stored in ChromaDB."""
    collection = _get_collection()
    
    if collection.count() == 0:
        return []
    
    # Get all metadata to find unique documents
    all_data = collection.get()
    
    docs_map = {}
    for metadata in all_data.get("metadatas", []):
        doc_id = metadata.get("doc_id", "unknown")
        if doc_id not in docs_map:
            docs_map[doc_id] = {
                "doc_id": doc_id,
                "filename": metadata.get("source", "Unknown"),
                "total_chunks": metadata.get("total_chunks", 0),
                "added_at": metadata.get("added_at", ""),
            }
    
    return list(docs_map.values())


def delete_document(doc_id: str) -> bool:
    """Delete all chunks of a document from ChromaDB by doc_id."""
    collection = _get_collection()
    
    # Find all chunk IDs for this document
    all_data = collection.get(where={"doc_id": doc_id})
    
    if not all_data["ids"]:
        return False
    
    collection.delete(ids=all_data["ids"])
    return True


def get_document_count() -> int:
    """Get the total number of chunks in ChromaDB."""
    collection = _get_collection()
    return collection.count()
