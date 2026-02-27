#!/bin/bash
# ─────────────────────────────────────────────────────────────
# Start MCP Server (local development)
# ─────────────────────────────────────────────────────────────

set -e

# Load .env if it exists
if [ -f ".env" ]; then
    export $(grep -v '^#' .env | xargs)
    echo "✅ Loaded .env"
fi

# Ensure we're in the project root
if [ ! -f "pyproject.toml" ]; then
    echo "❌ Run this script from the project root: ./scripts/start_mcp_server.sh"
    exit 1
fi

# Activate venv if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
    echo "✅ Virtual environment activated"
fi

echo "🚀 Starting MCP Server..."
echo "   Transport: stdio (local mode)"
echo "   Press Ctrl+C to stop"
echo ""

python -m src.mcp_server.server
