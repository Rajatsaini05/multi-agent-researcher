from __future__ import annotations
from sentence_transformers import SentenceTransformer
from src.config import settings, logger

_model = None


def get_embedding_model() -> SentenceTransformer:
    global _model
    if _model is None:
        logger.info(f"[Embeddings] Loading model: {settings.embedding_model}")
        _model = SentenceTransformer(settings.embedding_model)
        logger.info("[Embeddings] Model loaded successfully")
    return _model


def embed_text(text: str) -> list:
    model = get_embedding_model()
    embedding = model.encode(text, convert_to_numpy=True)
    return embedding.tolist()


def embed_texts(texts: list) -> list:
    model = get_embedding_model()
    logger.debug(f"[Embeddings] Batch embedding {len(texts)} texts")
    embeddings = model.encode(texts, convert_to_numpy=True, batch_size=32)
    return embeddings.tolist()
