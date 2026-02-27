# 🔬 Multi-Agent Research Assistant

> An AI-powered research system where specialized agents collaborate via LangGraph, using MCP-exposed tools, BERT embeddings, and ChromaDB RAG to produce comprehensive research reports.

**Live Demo:** [your-demo-url-here]

---

## Architecture

```
User → FastAPI → ResearchService → LangGraph Pipeline
                                        │
                              ┌─────────▼──────────┐
                              │    ORCHESTRATOR     │  ← GPT-4o (Supervisor)
                              │  (Routing Brain)    │
                              └──┬──────┬──────┬───┘
                                 │      │      │
                     ┌───────────▼─┐  ┌─▼──────▼────┐  ┌─────────────┐
                     │ WebSearch   │  │ Summarizer  │  │   Report    │
                     │   Agent     │  │   Agent     │  │   Agent     │
                     └──────┬──────┘  └──────┬──────┘  └──────┬──────┘
                            │                │                  │
                     ┌──────▼──────┐         │           ┌─────▼──────┐
                     │ MCP Server  │         │           │  ChromaDB  │
                     │  (Tools)    │         │           │  Retriever │
                     └──┬──┬──┬───┘         │           └────────────┘
                        │  │  │             │
                   Tavily Wiki News    BERT Embeddings
                                       → ChromaDB Store
```

## Tech Stack

| Layer | Technology | Why |
|---|---|---|
| Agent Orchestration | LangGraph | Purpose-built for multi-agent state machines |
| LLM | GPT-4o + Claude 3.5 (fallback) | Reliability via LangChain fallbacks |
| Tool Protocol | MCP (Model Context Protocol) | Standardized tool access for agents |
| Embeddings | BERT (all-MiniLM-L6-v2) | Fast, local, no API cost |
| Vector DB | ChromaDB | Local persistence, cosine similarity |
| Web Search | Tavily | Built for AI agents, structured output |
| Backend | FastAPI + async | Non-blocking for long-running jobs |
| Job Queue | Redis | Status tracking and TTL management |
| Frontend | Streamlit | Fast, clean, demo-friendly |
| Deployment | Docker Compose | All services in one command |

## Quick Start

### 1. Clone and configure
```bash
git clone https://github.com/yourusername/multi-agent-researcher
cd multi-agent-researcher
cp .env.example .env
# Edit .env with your API keys
```

### 2. Install dependencies
```bash
# Using uv (recommended)
pip install uv
uv pip install -r requirements.txt

# Or using pip
pip install -r requirements.txt
```

### 3. Run with Docker (recommended)
```bash
docker-compose up --build
```

### 4. Run locally
```bash
# Terminal 1 — MCP Server
python -m src.mcp_server.server

# Terminal 2 — FastAPI
uvicorn src.main:app --reload

# Terminal 3 — Streamlit UI
streamlit run ui/app.py
```

### 5. Access
- **UI:** http://localhost:8501
- **API Docs:** http://localhost:8000/docs
- **Health:** http://localhost:8000/health

## API Usage

### Start Research
```bash
curl -X POST "http://localhost:8000/research/?topic=Impact+of+AI+on+healthcare"
# Returns: { "job_id": "uuid", "status": "pending", "status_url": "/research/{id}/status" }
```

### Poll Status
```bash
curl "http://localhost:8000/research/{job_id}/status"
```

### Get Report
```bash
curl "http://localhost:8000/research/{job_id}/report"
```

## Project Structure

```
multi-agent-researcher/
├── src/
│   ├── main.py               # FastAPI entry point
│   ├── api/                  # Routes + Pydantic schemas
│   ├── agents/               # Agent implementations
│   ├── graph/                # LangGraph state, nodes, edges, builder
│   ├── mcp_server/           # MCP server + tools (web, wiki, news, files)
│   ├── vectordb/             # ChromaDB client, BERT embeddings, store, retriever
│   ├── llm/                  # LLM client, prompts, structured outputs
│   ├── services/             # Business logic
│   ├── storage/              # Report persistence
│   ├── config/               # Settings + logging
│   └── utils/                # Text processing, job tracking
├── ui/                       # Streamlit frontend
├── tests/                    # Unit + integration tests
└── docker-compose.yml        # All services
```

## Key Design Decisions

**Why LangGraph over plain LangChain agents?**
LangGraph models the agent workflow as a directed graph with proper state management. This enables true multi-agent coordination, conditional routing, and cycle detection — things that are painful to implement with vanilla LangChain agents.

**Why MCP instead of hardcoded tools?**
MCP standardizes how agents discover and call tools. Any agent can use any tool without knowing implementation details. This mirrors how production AI systems are being built at companies like Anthropic, Block, and others adopting the protocol.

**Why BERT (sentence-transformers) instead of OpenAI embeddings?**
100% local — no API cost, no latency, no rate limits. For a project that runs many embedding operations, this matters significantly. The `all-MiniLM-L6-v2` model is fast and performs well for semantic search tasks.

**Why Redis for job tracking instead of a database?**
Research jobs have a natural TTL (24h) and the data structure is simple key-value. Redis handles this perfectly with automatic expiry, and adding Postgres later is trivial since it's isolated in `job_tracker.py`.

## What I'd Do Differently at Scale

- Replace ChromaDB with **Weaviate** or **Pinecone** for horizontal scaling
- Add **LangSmith** tracing to observe and debug agent decisions
- Use **Celery + Redis** for a proper distributed task queue instead of FastAPI background tasks
- Add **evaluation metrics** (faithfulness, relevancy) using RAGAS framework
- Implement **streaming responses** via WebSockets so UI updates in real-time

## Running Tests

```bash
pytest tests/ -v
pytest tests/unit/ -v           # unit tests only
pytest tests/integration/ -v    # integration tests only
```

## Required API Keys

| Service | Get Key | Cost |
|---|---|---|
| OpenAI | platform.openai.com | Pay per token |
| Anthropic | console.anthropic.com | Pay per token |
| Tavily | tavily.com | 1000 free searches/month |
| NewsAPI | newsapi.org | Free tier available |

---

*Built as an AI/ML portfolio project demonstrating multi-agent systems, RAG, MCP, and production API design.*
