# 🔬 Multi-Agent Research Assistant — Local Setup Guide

> Run this project on any machine — Windows, Mac, or Linux.  
> Estimated setup time: **15–20 minutes**

---

## 📋 Table of Contents

- [What This Project Does](#what-this-project-does)
- [Prerequisites](#prerequisites)
- [Getting Your API Keys](#getting-your-api-keys)
- [Installation](#installation)
- [Method A — Docker (Recommended)](#method-a--docker-recommended)
- [Method B — Run Without Docker](#method-b--run-without-docker)
- [Verify Everything Works](#verify-everything-works)
- [Using the Application](#using-the-application)
- [Common Errors and Fixes](#common-errors-and-fixes)
- [How the Agents Work](#how-the-agents-work)

---

## What This Project Does

This is an AI-powered research assistant where multiple specialized agents collaborate to produce comprehensive research reports on any topic.

You give it a topic → AI agents gather data from the web, Wikipedia, and news → BERT embeddings store findings in a vector database → a final structured report is generated with citations.

**Tech stack:** Python 3.11 · LangGraph · MCP Server · ChromaDB · BERT · FastAPI · Redis · Streamlit · Docker

---

## Prerequisites

### Required on every machine

| Tool | Minimum Version | How to Check | Download |
|------|----------------|--------------|----------|
| Python | 3.11 | `python --version` | [python.org](https://python.org) |
| Docker Desktop | Latest | `docker --version` | [docker.com](https://docker.com) |
| Git | Any | `git --version` | [git-scm.com](https://git-scm.com) |

### Windows-specific notes

- Use **PowerShell** or **Windows Terminal** — not CMD
- Enable WSL2 in Docker Desktop settings for best performance
- If `python` doesn't work, try `python3` or `py`

### Mac-specific notes

- Install Homebrew first: `/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"`
- Then: `brew install python@3.11`
- Apple Silicon (M1/M2/M3): Docker Desktop works natively, no extra setup needed

### Linux-specific notes

- Install Docker Engine (not just Docker CLI): [docs.docker.com/engine/install](https://docs.docker.com/engine/install)
- Add your user to the docker group: `sudo usermod -aG docker $USER` then log out and back in

---

## Getting Your API Keys

You need **4 API keys**. All have free tiers — no credit card required for basic usage.

### 1. OpenAI API Key (Primary LLM)

1. Go to [platform.openai.com](https://platform.openai.com)
2. Create an account or log in
3. Click your profile icon (top right) → **API Keys**
4. Click **Create new secret key** → give it a name → **Create**
5. **Copy it immediately** — you cannot view it again

> 💰 Cost estimate: Each research job uses ~50,000 tokens ≈ $0.25 with GPT-4o

---

### 2. Anthropic API Key (Fallback LLM)

1. Go to [console.anthropic.com](https://console.anthropic.com)
2. Create an account or log in
3. Go to **Settings → API Keys → Create Key**
4. Copy the key

> This is the fallback — used automatically if OpenAI is unavailable or rate-limited

---

### 3. Tavily API Key (Web Search)

1. Go to [tavily.com](https://tavily.com)
2. Click **Get Started** → create a free account
3. Your API key is shown on the dashboard immediately
4. Free tier: **1,000 searches/month** — enough for extensive testing

---

### 4. NewsAPI Key (News Articles)

1. Go to [newsapi.org](https://newsapi.org)
2. Click **Get API Key** → register with email
3. Your key is emailed to you and shown in the dashboard
4. Free tier: **100 requests/day**

---

## Installation

### Step 1 — Get the project files

```bash
# Unzip the downloaded file
unzip multi-agent-researcher.zip
cd multi-agent-researcher
```

### Step 2 — Create your environment file

```bash
# Mac / Linux
cp .env.example .env

# Windows PowerShell
Copy-Item .env.example .env
```

### Step 3 — Fill in your API keys

Open `.env` in any text editor (Notepad, VS Code, nano) and replace the placeholder values:

```env
OPENAI_API_KEY=sk-proj-your-actual-key-here
ANTHROPIC_API_KEY=sk-ant-your-actual-key-here
TAVILY_API_KEY=tvly-your-actual-key-here
NEWS_API_KEY=your-actual-newsapi-key-here
```

Leave all other values as-is for now.

> ⚠️ Never share your `.env` file or commit it to GitHub. It's already in `.gitignore`.

---

## Method A — Docker (Recommended)

This starts all 4 services automatically with a single command. Best for most people.

### Step 1 — Make sure Docker Desktop is open and running

Look for the Docker whale icon in your taskbar/menu bar. It should say **"Docker Desktop is running"**.

### Step 2 — Build and start everything

```bash
docker-compose up --build
```

**What happens during build (first time only):**
- Downloads Python 3.11 base image (~200MB)
- Installs all Python packages (~500MB)
- The BERT embedding model downloads on first API call (~90MB)

> ⏳ First build: 5–10 minutes. Subsequent starts: under 30 seconds.

### Step 3 — Wait for all services to be ready

Watch the logs. You'll know it's ready when you see:

```
mar_api       | ✅ Embedding model pre-loaded (BERT all-MiniLM-L6-v2)
mar_api       | ✅ API running on http://0.0.0.0:8000
mar_mcp_server| [MCP] Starting with SSE transport on 0.0.0.0:8001
```

### Step 4 — Verify all 4 containers are running

```bash
docker-compose ps
```

Expected output:
```
NAME              STATUS     PORTS
mar_redis         running    0.0.0.0:6379->6379/tcp
mar_mcp_server    running    0.0.0.0:8001->8001/tcp
mar_api           running    0.0.0.0:8000->8000/tcp
mar_ui            running    0.0.0.0:8501->8501/tcp
```

If any container shows `exited`, see the [Common Errors](#common-errors-and-fixes) section.

### Step 5 — Open the app

| What | URL |
|------|-----|
| 🖥️ Main UI (use this) | http://localhost:8501 |
| 📖 API Docs (Swagger) | http://localhost:8000/docs |
| ❤️ Health Check | http://localhost:8000/health |

---

### Docker management commands

```bash
# View live logs for any service
docker-compose logs -f api
docker-compose logs -f mcp_server
docker-compose logs -f ui

# Restart a single service after changing its code
docker-compose restart api

# Stop all services (keeps data)
docker-compose down

# Full rebuild after changing code or requirements.txt
docker-compose down
docker-compose up --build

# Nuclear reset — deletes all stored data (ChromaDB, Redis)
docker-compose down -v
docker-compose up --build
```

---

## Method B — Run Without Docker

Use this if you prefer not to use Docker, or want to run and debug each component individually.

### Step 1 — Create a virtual environment

```bash
# Mac / Linux
python3.11 -m venv venv
source venv/bin/activate

# Windows PowerShell
python -m venv venv
venv\Scripts\Activate.ps1

# Windows CMD
venv\Scripts\activate.bat
```

You'll see `(venv)` in your terminal prompt when it's active.

### Step 2 — Install Python dependencies

```bash
pip install -r requirements.txt
```

> ⏳ Takes 3–5 minutes. Downloads ~600MB of packages.

### Step 3 — Start Redis

Redis is required for job status tracking. Use Docker just for Redis:

```bash
docker run -d -p 6379:6379 --name mar_redis redis:7-alpine
```

Verify it's running:
```bash
docker ps | grep redis
```

### Step 4 — Open 3 separate terminals

Make sure `(venv)` is active in each one.

**Terminal 1 — Start the FastAPI backend:**
```bash
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

Wait until you see:
```
INFO:     Application startup complete.
✅ Embedding model pre-loaded
✅ API running on http://0.0.0.0:8000
```

**Terminal 2 — Start the Streamlit UI:**
```bash
streamlit run ui/app.py --server.port 8501
```

**Terminal 3 — (Optional) Start MCP server in stdio mode:**

In local mode, the MCP server runs embedded inside the API process. You only need this terminal if you want to test MCP tools in isolation:

```bash
MCP_TRANSPORT=stdio python -m src.mcp_server.server
```

### Step 5 — Open the app

Same URLs as Docker:
- UI: http://localhost:8501
- API Docs: http://localhost:8000/docs

---

## Verify Everything Works

Run these checks in order. Each one tests a different layer. Fix any failures before moving on.

### Check 1 — Text processing (no API keys needed)

```bash
python -c "
from src.utils.text_processing import chunk_text
chunks = chunk_text('This is a test sentence. ' * 100, chunk_size=50)
print(f'PASS - Text chunking: {len(chunks)} chunks created')
"
```

Expected: `PASS - Text chunking: X chunks created`

---

### Check 2 — BERT embeddings (no API keys needed, downloads model ~90MB)

```bash
python -c "
from src.vectordb.embeddings import embed_text
vec = embed_text('testing bert embeddings')
print(f'PASS - Embeddings: {len(vec)} dimensions ({\"correct\" if len(vec) == 384 else \"wrong\"})')
"
```

Expected: `PASS - Embeddings: 384 dimensions (correct)`

> ⏳ First run downloads the BERT model. Takes 1–2 minutes on a good connection.

---

### Check 3 — ChromaDB vector store (no API keys needed)

```bash
python scripts/seed_vectordb.py
```

Expected output:
```
✅ Connected to ChromaDB
✅ Doc 1: 2 chunks stored
✅ Doc 2: 1 chunks stored
✅ Query: 'How do language models work?'
   Top result (0.847): Artificial intelligence is transforming...
✅ Seed complete! Your ChromaDB + BERT pipeline is working.
```

---

### Check 4 — Web search tool (needs Tavily API key)

```bash
python -c "
import asyncio
from src.mcp_server.tools.web_search import web_search
result = asyncio.run(web_search('latest AI research 2024', max_results=3))
if result.get('results'):
    print(f'PASS - Web search: {len(result[\"results\"])} results')
    print(f'  First result: {result[\"results\"][0][\"title\"]}')
else:
    print(f'FAIL - {result.get(\"error\", \"unknown error\")}')
"
```

---

### Check 5 — Wikipedia tool (no API key needed)

```bash
python -c "
import asyncio
from src.mcp_server.tools.wikipedia import wikipedia_fetch
result = asyncio.run(wikipedia_fetch('Artificial intelligence'))
print(f'PASS - Wikipedia: found={result[\"found\"]}, title={result.get(\"title\",\"\")}')
"
```

---

### Check 6 — Redis connection

```bash
python -c "
import asyncio, redis.asyncio as aioredis
async def test():
    try:
        r = await aioredis.from_url('redis://localhost:6379')
        await r.ping()
        print('PASS - Redis: connected')
    except Exception as e:
        print(f'FAIL - Redis: {e}')
asyncio.run(test())
"
```

---

### Check 7 — Health check API (needs FastAPI running)

```bash
curl http://localhost:8000/health
```

Expected:
```json
{"status": "healthy", "redis": "connected", "version": "1.0.0"}
```

---

### Check 8 — Unit tests (no API keys needed)

```bash
pytest tests/unit/ -v
```

Expected: All tests pass with green checkmarks.

---

## Using the Application

### Option 1 — Streamlit UI (easiest)

1. Open **http://localhost:8501**
2. Type a research topic in the text box
3. Click **🚀 Research**
4. Watch the agent activity panel on the left update in real-time
5. Once complete, the report appears with tabs for sections, key findings, and sources
6. Click **⬇️ Download Report** to save as Markdown

**Good research topics to try:**
- `"How does Retrieval-Augmented Generation improve LLM accuracy?"`
- `"The current state of autonomous AI agents in software development"`
- `"Impact of transformer models on natural language processing research"`

> ⏳ A research job takes **2–5 minutes** depending on topic complexity and API response times.

---

### Option 2 — Direct API calls

The FastAPI backend is fully usable without the UI.

**Start a research job:**
```bash
curl -X POST "http://localhost:8000/research/?topic=Impact+of+LLMs+on+software+development"
```

Response:
```json
{
  "job_id": "a1b2c3d4-...",
  "topic": "Impact of LLMs on software development",
  "status": "pending",
  "message": "Research job created. Poll /research/{job_id}/status for progress.",
  "status_url": "/research/a1b2c3d4-.../status"
}
```

**Check progress (run this repeatedly):**
```bash
curl "http://localhost:8000/research/a1b2c3d4-.../status"
```

Response includes:
- `status`: pending → running → completed (or failed)
- `current_agent`: which agent is active right now
- `progress_log`: timestamped list of what each agent did

**Get the final report:**
```bash
curl "http://localhost:8000/research/a1b2c3d4-.../report"
```

**Browse interactive API docs:**

Open http://localhost:8000/docs — you can test every endpoint directly from the browser.

---

## Common Errors and Fixes

### ❌ `pydantic_core.ValidationError: Extra inputs are not permitted`

**What it means:** Your `.env` file has a variable that isn't defined in the Settings class.

**Fix:** Open `src/config/settings.py` and make sure `extra="ignore"` is in the config:
```python
model_config = SettingsConfigDict(
    env_file=".env",
    env_file_encoding="utf-8",
    case_sensitive=False,
    extra="ignore",   # ← add this line
)
```

---

### ❌ MCP server keeps restarting in Docker

**What it means:** The server is trying to use `stdio` transport inside a container, which doesn't work.

**Fix:** Make sure your `docker-compose.yml` has this in the `mcp_server` service:
```yaml
mcp_server:
  environment:
    - MCP_TRANSPORT=sse
    - MCP_SERVER_HOST=0.0.0.0
    - MCP_SERVER_PORT=8001
```

Then rebuild:
```bash
docker-compose down
docker-compose up --build
```

---

### ❌ `AttributeError: 'NoneType' object has no attribute 'tools_changed'`

**What it means:** The MCP server's `get_capabilities()` call is passing `None` instead of a proper `NotificationOptions` object.

**Fix:** In `src/mcp_server/server.py`, update the `main()` function:
```python
from mcp.server.models import InitializationOptions, NotificationOptions

# Change this:
notification_options=None,

# To this:
notification_options=NotificationOptions(
    tools_changed=False,
    resources_changed=False,
    prompts_changed=False,
),
```

---

### ❌ `Connection refused` to Redis

**What it means:** Redis isn't running.

**Fix for Docker:**
```bash
docker-compose restart redis
docker-compose logs redis   # check for errors
```

**Fix for local:**
```bash
docker run -d -p 6379:6379 --name mar_redis redis:7-alpine
```

---

### ❌ `OPENAI_API_KEY` authentication error

**What it means:** The key in your `.env` is wrong or missing.

**Fix:**
1. Double-check the key at [platform.openai.com](https://platform.openai.com) → API Keys
2. Make sure there are no spaces or quotes around the key in `.env`:
   ```env
   OPENAI_API_KEY=sk-proj-abc123   ✅ correct
   OPENAI_API_KEY="sk-proj-abc123" ❌ wrong (quotes)
   OPENAI_API_KEY= sk-proj-abc123  ❌ wrong (space)
   ```
3. After editing `.env`, restart the containers: `docker-compose restart api`

---

### ❌ Docker build fails with `no space left on device`

**What it means:** Docker doesn't have enough disk space.

**Fix:**
```bash
# Remove unused Docker images and containers
docker system prune -a

# Then retry
docker-compose up --build
```

---

### ❌ Port already in use (e.g., `8000`, `8501`, `6379`)

**What it means:** Another application is using the same port.

**Fix — find and stop the conflicting process:**

Mac/Linux:
```bash
lsof -i :8000   # find process using port 8000
kill -9 <PID>   # kill it
```

Windows PowerShell:
```powershell
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

Or change the port in `docker-compose.yml`:
```yaml
ports:
  - "8080:8000"   # map to 8080 instead
```

---

### ❌ `ModuleNotFoundError` when running python commands

**What it means:** The virtual environment isn't activated, or you're running from the wrong directory.

**Fix:**
```bash
# Make sure you're in the project root (where pyproject.toml is)
cd multi-agent-researcher

# Activate venv
source venv/bin/activate    # Mac/Linux
venv\Scripts\Activate.ps1   # Windows

# Verify
python -c "import src; print('imports work')"
```

---

### ❌ Chromadb error on Windows: `sqlite3` version

**What it means:** Windows ships with an older SQLite that ChromaDB doesn't support.

**Fix:** Use Docker — it runs Linux inside the container and this problem doesn't exist.  
Or: `pip install pysqlite3-binary` and add this to the top of `src/vectordb/client.py`:
```python
__import__('pysqlite3')
import sys
sys.modules['sqlite3'] = sys.modules.pop('pysqlite3')
```

---

## How the Agents Work

Understanding the flow helps when debugging.

```
User submits topic
        │
        ▼
FastAPI creates job (Redis) → returns job_id immediately
        │
        ▼ (background task)
LangGraph pipeline starts
        │
        ▼
┌──────────────────────┐
│    ORCHESTRATOR      │  ← GPT-4o decides what to do next
│  (supervisor brain)  │
└──────┬───────────────┘
       │
       ├─► WEB SEARCH AGENT
       │     • Calls MCP server
       │     • MCP runs: Tavily / Wikipedia / NewsAPI
       │     • Results embedded with BERT → stored in ChromaDB
       │     • Returns to Orchestrator
       │
       ├─► SUMMARIZER AGENT
       │     • Queries ChromaDB via semantic search (BERT)
       │     • LLM condenses findings into structured summary
       │     • Returns to Orchestrator
       │
       └─► REPORT AGENT (final step)
             • Retrieves all findings from ChromaDB
             • LLM generates structured FinalReport
             • Saved as .md and .json in /reports/
             • Job marked complete in Redis
                      │
                      ▼
          User polls /research/{id}/report
                      │
                      ▼
              Structured report returned
```

### What MCP_TRANSPORT means

| Value | When to use | How it works |
|-------|-------------|--------------|
| `stdio` | Local dev, running MCP as subprocess | Agents spawn MCP as a child process, communicate via stdin/stdout |
| `sse` | Docker, any networked environment | MCP runs as an HTTP server, agents connect via Server-Sent Events |

The project auto-detects this via the `MCP_TRANSPORT` environment variable. Docker always uses `sse`.

---

## Quick Reference Card

```bash
# Start everything (Docker)
docker-compose up --build

# Stop everything
docker-compose down

# View logs
docker-compose logs -f api
docker-compose logs -f mcp_server

# Restart after code change
docker-compose restart api

# Test core pipeline (no API keys needed)
python scripts/seed_vectordb.py

# Run unit tests
pytest tests/unit/ -v

# Check API health
curl http://localhost:8000/health
```

**URLs when running:**
- UI → http://localhost:8501
- API Docs → http://localhost:8000/docs  
- Health → http://localhost:8000/health

---

*Built as an AI/ML portfolio project. Stack: Python 3.11 · LangGraph · MCP · ChromaDB · BERT · FastAPI · Redis · Streamlit · Docker*
