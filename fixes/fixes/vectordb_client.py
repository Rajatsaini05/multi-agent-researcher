from __future__ import annotations
import chromadb
from chromadb.config import Settings as ChromaSettings
from src.config import settings, logger

_client = None


def get_chroma_client() -> chromadb.PersistentClient:
    global _client
    if _client is None:
        logger.info(f"[ChromaDB] Initializing at: {settings.chroma_persist_dir}")
        _client = chromadb.PersistentClient(
            path=settings.chroma_persist_dir,
            settings=ChromaSettings(anonymized_telemetry=False),
        )
    return _client


def get_or_create_collection(collection_name=None):
    name = collection_name or settings.chroma_collection_name
    client = get_chroma_client()
    collection = client.get_or_create_collection(
        name=name,
        metadata={"hnsw:space": "cosine"},
    )
    logger.debug(f"[ChromaDB] Collection ready: {name!r}")
    return collection
