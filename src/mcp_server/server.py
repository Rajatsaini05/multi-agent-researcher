"""
MCP Server -- exposes research tools via Model Context Protocol.

This file is ONLY run as a standalone process:
    python -m src.mcp_server.server

It is NEVER imported by agents or other modules.
Agents import tools directly from src.mcp_server.tools.*
"""

import asyncio
import json
import os

from src.config import logger, setup_logging

setup_logging()


def _build_server():
    """Build and return the MCP server with all tools registered."""
    from mcp.server import Server
    from mcp import types

    app = Server("multi-agent-researcher-mcp")

    # ── Version-safe NotificationOptions ─────────────────────
    def get_notification_options():
        try:
            from mcp.server.models import NotificationOptions
            return NotificationOptions(tools_changed=False, resources_changed=False, prompts_changed=False)
        except (ImportError, TypeError):
            pass
        try:
            from mcp.types import NotificationOptions
            return NotificationOptions()
        except (ImportError, TypeError):
            pass
        class _Fallback:
            tools_changed = False
            resources_changed = False
            prompts_changed = False
        return _Fallback()

    # ── Tool definitions ──────────────────────────────────────
    TOOLS = [
        types.Tool(
            name="web_search",
            description="Search the web for current information, facts, and recent developments.",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {"type": "string"},
                    "max_results": {"type": "integer", "default": 5},
                },
                "required": ["query"],
            },
        ),
        types.Tool(
            name="wikipedia_fetch",
            description="Fetch a Wikipedia article for background info and definitions.",
            inputSchema={
                "type": "object",
                "properties": {
                    "topic": {"type": "string"},
                    "sentences": {"type": "integer", "default": 10},
                },
                "required": ["topic"],
            },
        ),
        types.Tool(
            name="news_fetch",
            description="Fetch recent news articles on a topic.",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {"type": "string"},
                    "days_back": {"type": "integer", "default": 7},
                    "max_articles": {"type": "integer", "default": 5},
                },
                "required": ["query"],
            },
        ),
        types.Tool(
            name="file_reader",
            description="Read content from PDF or text files.",
            inputSchema={
                "type": "object",
                "properties": {
                    "file_path": {"type": "string"},
                    "max_pages": {"type": "integer", "default": 20},
                },
                "required": ["file_path"],
            },
        ),
    ]

    # ── Register handlers using low-level API ─────────────────
    # Using request_handlers directly for maximum SDK version compatibility
    from mcp.server import NotificationOptions as _NO
    from mcp.server.models import InitializationOptions

    @app.list_tools()
    async def handle_list_tools():
        return TOOLS

    @app.call_tool()
    async def handle_call_tool(name: str, arguments: dict):
        from src.mcp_server.tools.web_search import web_search
        from src.mcp_server.tools.wikipedia import wikipedia_fetch
        from src.mcp_server.tools.news_fetch import news_fetch
        from src.mcp_server.tools.file_reader import file_reader

        logger.info(f"[MCP] Tool called: {name!r}")
        try:
            if name == "web_search":
                result = await web_search(arguments["query"], arguments.get("max_results", 5))
            elif name == "wikipedia_fetch":
                result = await wikipedia_fetch(arguments["topic"], arguments.get("sentences", 10))
            elif name == "news_fetch":
                result = await news_fetch(arguments["query"], arguments.get("days_back", 7), arguments.get("max_articles", 5))
            elif name == "file_reader":
                result = await file_reader(arguments["file_path"], arguments.get("max_pages", 20))
            else:
                result = {"error": f"Unknown tool: {name}"}
        except Exception as e:
            logger.error(f"[MCP] Tool {name!r} error: {e}")
            result = {"tool": name, "error": str(e)}

        return [types.TextContent(type="text", text=json.dumps(result, indent=2))]

    def get_init_options():
        return InitializationOptions(
            server_name="multi-agent-researcher-mcp",
            server_version="1.0.0",
            capabilities=app.get_capabilities(
                notification_options=get_notification_options(),
                experimental_capabilities={},
            ),
        )

    return app, get_init_options


async def run_stdio():
    from mcp.server.stdio import stdio_server
    logger.info("[MCP] Starting with stdio transport (local dev mode)")
    app, get_init_options = _build_server()
    async with stdio_server() as (read_stream, write_stream):
        await app.run(read_stream, write_stream, get_init_options())


async def run_sse(host: str = "0.0.0.0", port: int = 8001):
    logger.info(f"[MCP] Starting with SSE transport on {host}:{port}")
    app, get_init_options = _build_server()

    from mcp.server.sse import SseServerTransport
    from starlette.applications import Starlette
    from starlette.routing import Mount, Route
    from starlette.responses import Response
    import uvicorn

    sse = SseServerTransport("/messages/")

    async def handle_sse(request):
        async with sse.connect_sse(request.scope, request.receive, request._send) as streams:
            await app.run(streams[0], streams[1], get_init_options())
        return Response()

    starlette_app = Starlette(routes=[
        Route("/sse", endpoint=handle_sse),
        Mount("/messages/", app=sse.handle_post_message),
    ])

    config = uvicorn.Config(starlette_app, host=host, port=port, log_level="info")
    server = uvicorn.Server(config)
    await server.serve()


async def main():
    transport = os.getenv("MCP_TRANSPORT", "sse").lower()
    host = os.getenv("MCP_SERVER_HOST", "0.0.0.0")
    port = int(os.getenv("MCP_SERVER_PORT", "8001"))

    if transport == "stdio":
        await run_stdio()
    else:
        await run_sse(host=host, port=port)


if __name__ == "__main__":
    asyncio.run(main())