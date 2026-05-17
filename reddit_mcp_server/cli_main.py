import argparse
import logging
from importlib.metadata import PackageNotFoundError, version
import sys


def main() -> None:
    """Entry point for the reddit-mcp-server CLI."""
    parser = argparse.ArgumentParser(description="Reddit MCP Server")
    parser.add_argument(
        "--transport",
        type=str,
        choices=["stdio", "sse", "http", "streamable-http"],
        default="stdio",
        help="Transport protocol to use (stdio, sse, http, streamable-http)",
    )
    parser.add_argument(
        "--log-level",
        type=str,
        choices=["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"],
        default="INFO",
        help="Logging verbosity for server startup and requests",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {_package_version()}",
    )

    args = parser.parse_args()

    # Configure logging BEFORE importing/creating the server so startup logs are captured
    logging.basicConfig(
        level=getattr(logging, args.log_level),
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        stream=sys.stderr,
    )

    from reddit_mcp_server.server import create_mcp_server

    mcp = create_mcp_server()
    mcp.run(transport=args.transport)


def _package_version() -> str:
    """Return the installed package version, or a fallback when running from source."""
    try:
        return version("reddit-mcp-server")
    except PackageNotFoundError:
        return "0.1.0"


if __name__ == "__main__":
    main()
