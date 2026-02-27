# Architecture — Multi-Agent Research Assistant

## Overview

This system uses a **Supervisor Pattern** multi-agent architecture where one Orchestrator agent
manages a team of specialized sub-agents. Every agent communicates through a shared LangGraph
state, and all external tool access goes through a centralized MCP server.

---

## System Components

### 1. FastAPI Backend (`src/main.py`)
Entry point for the API. Handles HTTP requests, runs the research pipeline as a
background task, and serves results via polling endpoints.

### 2. LangGraph Pipeline (`src/graph/`)
The core multi-agent workflow. Four nodes connected in a supervisor pattern:

```
START
  │
  ▼
[ORCHESTRATOR] ──────────────────────────────────────┐
  │                                                   │
  ├──► [WEB_SEARCH_AGENT] → back to orchestrator      │
  │         • Tavily web search                       │
  │         • Wikipedia fetch                         │
  │         • NewsAPI articles                        │
  │         • All via MCP server                     │
  │                                                   │
  ├──► [SUMMARIZER_AGENT] → back to orchestrator      │
  │         • Retrieves from ChromaDB via BERT RAG   │
  │         • Produces structured SummaryOutput       │
  │                                                   │
  └──► [REPORT_AGENT] → END                          │
            • Pulls all findings from ChromaDB        │
            • Generates FinalReport (structured)      │
            • Saves to /reports/ folder              ◄┘
```

### 3. MCP Server (`src/mcp_server/`)
Anthropic's Model Context Protocol server. Exposes 4 tools:
- `web_search` — Tavily API (purpose-built for AI agents)
- `wikipedia_fetch` — Wikipedia API
- `news_fetch` — NewsAPI
- `file_reader` — PDF and text file extraction

Agents call these tools through the standardized MCP interface.
This means tools can be swapped/added without changing agent code.

### 4. Vector DB Layer (`src/vectordb/`)
Every piece of information gathered by agents is:
1. Split into chunks (`utils/text_processing.py`)
2. Embedded via BERT (`all-MiniLM-L6-v2` from sentence-transformers)
3. Stored in ChromaDB with metadata (job_id, source, agent)
4. Retrieved semantically when agents need context

This acts as shared memory for all agents within a research job.

### 5. Agent Classes (`src/agents/`)
Standalone classes containing the business logic for each agent.
The LangGraph nodes in `graph/nodes.py` are thin wrappers that call these.

### 6. Redis Job Tracker (`src/utils/job_tracker.py`)
Since research takes 2-5 minutes, jobs run as FastAPI background tasks.
Redis stores job status, progress logs, and report paths with a 24h TTL.

---

## Data Flow

```
User Input (topic)
      │
      ▼
FastAPI POST /research/
      │
      ├── Create job in Redis (status: pending)
      └── Launch background task
                │
                ▼
        Initialize ResearchState
                │
                ▼
        LangGraph pipeline starts
                │
                ├── Orchestrator decides: web_search
                │
                ├── WebSearchAgent runs:
                │   ├── Calls MCP server tools
                │   ├── Gets Tavily + Wikipedia + News results
                │   └── Stores chunks → ChromaDB (BERT embeddings)
                │
                ├── Orchestrator decides: summarizer
                │
                ├── SummarizerAgent runs:
                │   ├── Queries ChromaDB (semantic retrieval)
                │   └── LLM produces structured SummaryOutput
                │
                ├── Orchestrator decides: report_agent
                │
                └── ReportAgent runs:
                    ├── retrieve_all_for_job() from ChromaDB
                    ├── LLM generates FinalReport (Pydantic schema)
                    ├── Saved as .md and .json to /reports/
                    └── Redis job marked: completed
                              │
                              ▼
              FastAPI GET /research/{id}/report
                              │
                              ▼
                    User gets structured report
```

---

## Key Design Decisions

### Why LangGraph over plain LangChain agents?
LangGraph models agent workflows as directed graphs with typed state.
This gives us: proper multi-agent state sharing, conditional routing,
cycle detection, and error recovery — all built in.

### Why MCP for tool access?
MCP standardizes how agents discover and call tools. Any agent can
use any tool without knowing implementation details. Tools can be
added or swapped without changing agent code. This is how
production AI systems are being built in 2024-2025.

### Why BERT embeddings locally instead of OpenAI?
- Zero embedding API cost (important at scale)
- No rate limits on embeddings
- `all-MiniLM-L6-v2` is fast (384 dimensions) and accurate enough for
  semantic search — benchmarks show >90% retrieval accuracy on this task

### Why two LLM providers?
Using `.with_fallbacks([claude])` on the GPT-4o client means:
- Automatic failover if OpenAI is down
- Can switch to cheaper model for simpler tasks
- No code changes needed when switching providers

### Why Redis instead of a database for job tracking?
- Research jobs naturally expire (24h TTL built in)
- Simple key-value structure
- No schema migrations
- Easy to add Postgres later since all job logic is in `job_tracker.py`

---

## Scaling Considerations

| Current (MVP) | Production |
|---|---|
| ChromaDB (local) | Pinecone or Weaviate |
| FastAPI background tasks | Celery + Redis queue |
| Local file storage | S3 / GCS |
| Single MCP server | Load-balanced MCP cluster |
| In-memory state | LangGraph persistence layer |
