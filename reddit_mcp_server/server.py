import logging
from contextlib import asynccontextmanager
from typing import Any, AsyncIterator

from fastmcp import FastMCP

from reddit_mcp_server.http_client import reddit_http
from reddit_mcp_server.tools.read import register_read_tools

logger = logging.getLogger(__name__)


@asynccontextmanager
async def app_lifespan(server: FastMCP) -> AsyncIterator[Any]:
    # Startup
    logger.info("="*70)
    logger.info("🔴 Reddit MCP Server (Read-Only Mode)")
    logger.info("="*70)
    try:
        yield
    finally:
        # Teardown
        logger.info("="*70)
        logger.info("Shutting down...")
        logger.info("="*70)
        await reddit_http.close()


def create_mcp_server() -> FastMCP:
    """Create and configure the MCP server (read-only)."""
    mcp = FastMCP("reddit-mcp-server", lifespan=app_lifespan)
    
    # Register read-only tools
    logger.info("📖 Registering read-only tools (5 tools)")
    register_read_tools(mcp)
    logger.info("✅ Server ready with read-only Reddit tools")
    
    return mcp
