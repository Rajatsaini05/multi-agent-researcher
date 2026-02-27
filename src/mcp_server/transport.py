"""
MCP Transport Configuration.

Handles how the MCP server communicates with clients.

Two transport modes:
- stdio: For local development — client and server communicate via stdin/stdout.
         This is the default when running locally.
- sse:   For deployed environments — server-sent events over HTTP.
         Use this when the MCP server runs as a separate Docker container.

The transport is selected via the MCP_TRANSPORT env variable.
"""

import os
from enum import Enum
from src.config import logger


class TransportMode(str, Enum):
    STDIO = "stdio"
    SSE = "sse"


def get_transport_mode() -> TransportMode:
    """Determine transport mode from environment."""
    mode = os.getenv("MCP_TRANSPORT", "stdio").lower()
    if mode == "sse":
        logger.info("[Transport] Using SSE transport (deployed mode)")
        return TransportMode.SSE
    logger.info("[Transport] Using stdio transport (local mode)")
    return TransportMode.STDIO


def get_mcp_client_config() -> dict:
    """
    Returns the config dict needed to connect an MCP client to this server.

    Use this in agent code to connect to the MCP server:
        from src.mcp_server.transport import get_mcp_client_config
        config = get_mcp_client_config()
    """
    mode = get_transport_mode()

    if mode == TransportMode.STDIO:
        return {
            "transport": "stdio",
            "command": "python",
            "args": ["-m", "src.mcp_server.server"],
        }
    else:
        host = os.getenv("MCP_SERVER_HOST", "localhost")
        port = int(os.getenv("MCP_SERVER_PORT", "8001"))
        return {
            "transport": "sse",
            "url": f"http://{host}:{port}/sse",
        }
