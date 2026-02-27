import uuid
from datetime import datetime
from src.vectordb.client import get_or_create_collection
from src.vectordb.embeddings import embed_texts
from src.config import logger


def store_findings(
    job_id: str,
    content: str,
    source: str,
    agent: str,
    metadata: dict | None = None,
) -> list[str]:
    """
    Store research findings in ChromaDB.
    Content is chunked before embedding so we don't hit token limits.
    Returns list of document IDs stored.
    """
    from src.utils.text_processing import chunk_text

    collection = get_or_create_collection()
    chunks = chunk_text(content)

    if not chunks:
        logger.warning(f"[VectorDB] No chunks generated for content from {source!r}")
        return []

    doc_ids = [str(uuid.uuid4()) for _ in chunks]
    embeddings = embed_texts(chunks)

    meta_base = {
        "job_id": job_id,
        "source": source,
        "agent": agent,
        "stored_at": datetime.utcnow().isoformat(),
        **(metadata or {}),
    }

    # ChromaDB requires metadata per document
    metadatas = [{**meta_base, "chunk_index": i} for i in range(len(chunks))]

    collection.add(
        ids=doc_ids,
        embeddings=embeddings,
        documents=chunks,
        metadatas=metadatas,
    )

    logger.info(
        f"[VectorDB] Stored {len(chunks)} chunks | job={job_id} | source={source!r} | agent={agent!r}"
    )
    return doc_ids


def check_existing(job_id: str, query: str, threshold: float = 0.85) -> bool:
    """
    Check if similar content has already been stored for this job.
    Prevents agents from duplicating research effort.
    """
    from src.vectordb.embeddings import embed_text

    collection = get_or_create_collection()
    embedding = embed_text(query)

    results = collection.query(
        query_embeddings=[embedding],
        n_results=1,
        where={"job_id": job_id},
    )

    if results["distances"] and results["distances"][0]:
        # ChromaDB cosine distance: 0 = identical, 1 = opposite
        similarity = 1 - results["distances"][0][0]
        if similarity >= threshold:
            logger.debug(
                f"[VectorDB] Similar content exists (similarity={similarity:.2f}) — skipping"
            )
            return True

    return False
