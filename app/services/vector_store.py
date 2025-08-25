# app/services/vector_store.py
import chromadb
from typing import List, Dict
from openai import OpenAI
from app.core.config import Settings

settings = Settings()
client = OpenAI(api_key=settings.OPENAI_API_KEY)

chroma_client = chromadb.PersistentClient(path=settings.CHROMA_PERSIST_DIR)
collection = chroma_client.get_or_create_collection(
    name="knowledge_base",
    metadata={"hnsw:space": "cosine"}
)

def _embed_texts(texts: List[str]) -> List[List[float]]:
    # batch embed with OpenAI 1.x client
    resp = client.embeddings.create(
        model=settings.EMBEDDING_MODEL,
        input=texts
    )
    return [d.embedding for d in resp.data]

def chunk_text(text: str, max_chars: int = 1200, overlap: int = 200) -> List[str]:
    # naive chunker
    chunks = []
    start = 0
    n = len(text)
    while start < n:
        end = min(start + max_chars, n)
        chunks.append(text[start:end])
        start = end - overlap
        if start < 0:
            start = 0
        if start >= n:
            break
    # simple cleanup
    return [c.strip() for c in chunks if c.strip()]

def index_document(doc_id: int, content: str) -> Dict[str, int]:
    chunks = chunk_text(content)
    if not chunks:
        return {"chunks_indexed": 0}

    embeddings = _embed_texts(chunks)
    ids = [f"doc{doc_id}_chunk{i}" for i in range(len(chunks))]
    metadatas = [{"doc_id": str(doc_id), "chunk_index": i} for i in range(len(chunks))]

    collection.add(
        ids=ids,
        embeddings=embeddings,
        documents=chunks,
        metadatas=metadatas
    )
    return {"chunks_indexed": len(chunks)}

def retrieve_context(query: str, top_k: int = 4) -> List[Dict]:
    q_emb = _embed_texts([query])[0]
    res = collection.query(
        query_embeddings=[q_emb],
        n_results=top_k,
        include=["documents", "metadatas", "distances"]
    )
    hits = []
    for i in range(len(res["ids"][0])):
        hits.append({
            "text": res["documents"][0][i],
            "meta": res["metadatas"][0][i],
            "score": float(res["distances"][0][i])
        })
    return hits
