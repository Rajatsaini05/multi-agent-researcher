from src.vectordb.client import get_or_create_collection
from src.vectordb.embeddings import embed_text
from src.config import logger


def retrieve_findings(
    job_id: str,
    query: str,
    n_results: int = 10,
    agent_filter: str | None = None,
) -> list[dict]:
    """
    Query ChromaDB for the most relevant research findings.
    Used by the report agent to gather all context before writing.
    """
    collection = get_or_create_collection()
    embedding = embed_text(query)

    where_filter: dict = {"job_id": job_id}
    if agent_filter:
        where_filter["agent"] = agent_filter

    results = collection.query(
        query_embeddings=[embedding],
        n_results=n_results,
        where=where_filter,
        include=["documents", "metadatas", "distances"],
    )

    findings = []
    docs = results.get("documents", [[]])[0]
    metas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]

    for doc, meta, dist in zip(docs, metas, distances):
        findings.append({
            "content": doc,
            "source": meta.get("source", "unknown"),
            "agent": meta.get("agent", "unknown"),
            "relevance_score": round(1 - dist, 4),
            "stored_at": meta.get("stored_at", ""),
        })

    logger.info(
        f"[VectorDB] Retrieved {len(findings)} findings | job={job_id} | query={query!r}"
    )
    return findings


def retrieve_all_for_job(job_id: str) -> list[dict]:
    """
    Retrieve ALL stored findings for a job — used for final report compilation.
    No semantic filtering, just dump everything stored under this job.
    """
    collection = get_or_create_collection()

    results = collection.get(
        where={"job_id": job_id},
        include=["documents", "metadatas"],
    )

    findings = []
    docs = results.get("documents", [])
    metas = results.get("metadatas", [])

    for doc, meta in zip(docs, metas):
        findings.append({
            "content": doc,
            "source": meta.get("source", "unknown"),
            "agent": meta.get("agent", "unknown"),
            "stored_at": meta.get("stored_at", ""),
        })

    logger.info(f"[VectorDB] Retrieved all {len(findings)} findings for job={job_id}")
    return findings
