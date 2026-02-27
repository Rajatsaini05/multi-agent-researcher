# Fix Instructions

Replace these files in your project. The filename tells you exactly where each file goes.

## File mapping

| Downloaded file               | Replace this file in your project                    |
|-------------------------------|------------------------------------------------------|
| mcp_server__init__.py         | src/mcp_server/__init__.py                           |
| mcp_tools__init__.py          | src/mcp_server/tools/__init__.py                     |
| agents__init__.py             | src/agents/__init__.py                               |
| vectordb__init__.py           | src/vectordb/__init__.py                             |
| llm__init__.py                | src/llm/__init__.py                                  |
| llm_prompts__init__.py        | src/llm/prompts/__init__.py                          |
| utils__init__.py              | src/utils/__init__.py                                |
| services__init__fixed.py      | src/services/__init__.py                             |
| storage__init__.py            | src/storage/__init__.py                              |
| api__init__.py                | src/api/__init__.py                                  |
| api_routes__init__.py         | src/api/routes/__init__.py                           |
| api_schemas__init__.py        | src/api/schemas/__init__.py                          |
| graph__init__.py              | src/graph/__init__.py                                |
| graph_nodes.py                | src/graph/nodes.py                                   |
| graph_builder.py              | src/graph/builder.py                                 |
| vectordb_client.py            | src/vectordb/client.py                               |
| vectordb_embeddings.py        | src/vectordb/embeddings.py                           |
| web_search_tool.py            | src/mcp_server/tools/web_search.py                   |
| wikipedia_tool.py             | src/mcp_server/tools/wikipedia.py                    |
| news_fetch_tool.py            | src/mcp_server/tools/news_fetch.py                   |
| research_service.py           | src/services/research_service.py                     |
| api_routes_research.py        | src/api/routes/research.py                           |
| main.py                       | src/main.py                                          |

## After replacing, run:

    uvicorn src.main:app --reload --port 8000

## What was fixed and why

### Problem 1 - X | None syntax (TypeError: unsupported operand type)
Python 3.10+ supports `X | None` for type hints at runtime.
On some setups with certain package versions this fails at module level.
Fix: Added `from __future__ import annotations` to all affected files.
This makes ALL annotations strings (lazy), evaluated only when needed.

### Problem 2 - Eager imports in __init__.py files
Every __init__.py was importing everything at module load time.
This created a chain: main.py -> api -> services -> graph -> agents -> vectordb -> chromadb crash.
Fix: All __init__.py files are now empty. Each file imports only what it needs, locally.

### Problem 3 - graph/builder.py built the graph at import time
`research_graph = build_research_graph()` ran at module level.
This triggered LangGraph, which triggered all nodes, which triggered all agents.
Fix: `research_graph` is now a lazy proxy. Graph builds only when first used.

### Problem 4 - src/graph/nodes.py imported agent classes at module level
Fix: All agent imports moved inside the async functions. They load on first call only.
