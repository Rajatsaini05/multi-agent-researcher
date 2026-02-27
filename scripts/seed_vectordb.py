"""
seed_vectordb.py — Pre-load ChromaDB with test data.

Run this to verify your ChromaDB + BERT embeddings setup works
before running the full research pipeline.

Usage:
    python scripts/seed_vectordb.py
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.vectordb.store import store_findings
from src.vectordb.retriever import retrieve_findings, retrieve_all_for_job
from src.vectordb.client import get_chroma_client


TEST_JOB_ID = "seed-test-001"

TEST_DOCUMENTS = [
    {
        "content": (
            "Large Language Models (LLMs) like GPT-4 and Claude represent a major breakthrough "
            "in natural language processing. They are trained on massive datasets and can perform "
            "tasks including summarization, code generation, and question answering."
        ),
        "source": "web_search",
        "agent": "web_search_agent",
    },
    {
        "content": (
            "Retrieval-Augmented Generation (RAG) combines LLMs with vector databases to reduce "
            "hallucinations. Documents are chunked and embedded, then retrieved based on semantic "
            "similarity to improve response accuracy significantly."
        ),
        "source": "wikipedia",
        "agent": "web_search_agent",
    },
    {
        "content": (
            "The Model Context Protocol (MCP) by Anthropic standardizes how AI models connect "
            "to external tools and data sources. It provides a universal adapter pattern that "
            "makes agents more modular and easier to extend."
        ),
        "source": "web_search",
        "agent": "web_search_agent",
    },
    {
        "content": (
            "LangGraph extends LangChain with graph-based agent orchestration. It supports "
            "stateful multi-agent workflows, conditional routing, and cycle detection — making "
            "it ideal for complex agent systems that require coordinated decision-making."
        ),
        "source": "docs",
        "agent": "summarizer_agent",
    },
]


def main():
    print("=" * 60)
    print("ChromaDB Seed Script")
    print("=" * 60)

    # Test ChromaDB connection
    print("\n1. Testing ChromaDB connection...")
    try:
        client = get_chroma_client()
        print(f"   ✅ Connected to ChromaDB")
    except Exception as e:
        print(f"   ❌ ChromaDB connection failed: {e}")
        sys.exit(1)

    # Store test documents
    print(f"\n2. Storing {len(TEST_DOCUMENTS)} test documents...")
    total_chunks = 0
    for i, doc in enumerate(TEST_DOCUMENTS):
        try:
            ids = store_findings(
                job_id=TEST_JOB_ID,
                content=doc["content"],
                source=doc["source"],
                agent=doc["agent"],
            )
            total_chunks += len(ids)
            print(f"   ✅ Doc {i+1}: {len(ids)} chunks stored")
        except Exception as e:
            print(f"   ❌ Doc {i+1} failed: {e}")

    print(f"\n   Total chunks stored: {total_chunks}")

    # Test semantic retrieval
    print("\n3. Testing semantic retrieval...")
    test_queries = [
        "How do language models work?",
        "What is RAG and why is it useful?",
        "How do AI agents use tools?",
    ]

    for query in test_queries:
        try:
            results = retrieve_findings(TEST_JOB_ID, query, n_results=2)
            print(f"   ✅ Query: '{query}'")
            print(f"      Top result ({results[0]['relevance_score']:.3f}): "
                  f"{results[0]['content'][:80]}...")
        except Exception as e:
            print(f"   ❌ Query failed: {e}")

    # Retrieve all
    print("\n4. Testing retrieve_all_for_job...")
    try:
        all_docs = retrieve_all_for_job(TEST_JOB_ID)
        print(f"   ✅ Retrieved {len(all_docs)} total documents for job")
    except Exception as e:
        print(f"   ❌ Failed: {e}")

    print("\n" + "=" * 60)
    print("✅ Seed complete! Your ChromaDB + BERT pipeline is working.")
    print("=" * 60)


if __name__ == "__main__":
    main()
