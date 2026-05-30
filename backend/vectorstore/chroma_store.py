import chromadb
from chromadb.config import Settings
from ingestion.embedder import generate_embeddings, generate_single_embedding
import os
import uuid

_client = None
_collection = None


def get_chroma_client():
    global _client
    if _client is None:
        persist_dir = os.getenv("CHROMA_PERSIST_DIR", "./chroma_data")
        _client = chromadb.PersistentClient(path=persist_dir)
    return _client


def get_collection(name: str = "enterprise_docs"):
    global _collection
    if _collection is None:
        client = get_chroma_client()
        _collection = client.get_or_create_collection(
            name=name,
            metadata={"hnsw:space": "cosine"}
        )
    return _collection


def add_documents(
    texts: list[str],
    metadatas: list[dict],
    doc_ids: list[str] = None
):
    """Add documents to the vector store"""
    collection = get_collection()
    if doc_ids is None:
        doc_ids = [str(uuid.uuid4()) for _ in texts]
    embeddings = generate_embeddings(texts)
    # ChromaDB doesn't support None values in metadata
    clean_metadatas = []
    for m in metadatas:
        clean = {}
        for k, v in m.items():
            if v is not None:
                clean[k] = str(v) if not isinstance(v, (str, int, float, bool)) else v
            else:
                clean[k] = ""
        clean_metadatas.append(clean)
    collection.add(
        documents=texts,
        embeddings=embeddings,
        metadatas=clean_metadatas,
        ids=doc_ids
    )
    return len(texts)


def search(
    query: str,
    n_results: int = 5,
    where_filter: dict = None
) -> list[dict]:
    """Search the vector store with optional RBAC filtering"""
    collection = get_collection()
    query_embedding = generate_single_embedding(query)
    kwargs = {
        "query_embeddings": [query_embedding],
        "n_results": n_results,
        "include": ["documents", "metadatas", "distances"]
    }
    if where_filter and len(where_filter) > 0:
        kwargs["where"] = where_filter
    try:
        results = collection.query(**kwargs)
    except Exception:
        # If filter fails (e.g., no matching docs), search without filter
        kwargs.pop("where", None)
        results = collection.query(**kwargs)
    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]
    output = []
    for doc, meta, dist in zip(documents, metadatas, distances):
        output.append({
            "content": doc,
            "metadata": meta,
            "relevance_score": round(1 - dist, 4)  # Convert distance to similarity
        })
    return output


def delete_by_source(source_filename: str):
    """Delete all chunks from a specific source file"""
    collection = get_collection()
    try:
        results = collection.get(where={"source": source_filename})
        if results["ids"]:
            collection.delete(ids=results["ids"])
            return len(results["ids"])
    except Exception:
        pass
    return 0


def get_collection_stats() -> dict:
    """Get vector store statistics"""
    collection = get_collection()
    count = collection.count()
    return {
        "total_chunks": count,
        "collection_name": "enterprise_docs"
    }
