import logging
from contextlib import asynccontextmanager
from typing import Any, AsyncIterator

from fastmcp import FastMCP

from reddit_mcp_server.http_client import reddit_http
from reddit_mcp_server.drivers.browser import browser_driver
from reddit_mcp_server.tools.read_tools import register_read_tools
from reddit_mcp_server.tools.write_tools import register_write_tools

logger = logging.getLogger(__name__)

@asynccontextmanager
async def app_lifespan(server: FastMCP) -> AsyncIterator[Any]:
    # Startup
    logger.info("Reddit MCP Server starting...")
    try:
        yield
    finally:
        # Teardown
        logger.info("Reddit MCP Server shutting down...")
        await reddit_http.close()
        await browser_driver.close()


def create_mcp_server() -> FastMCP:
    """Create and configure the MCP server."""
    mcp = FastMCP("reddit-mcp-server", lifespan=app_lifespan)
    
    register_read_tools(mcp)
    register_write_tools(mcp)
    
    return mcp
