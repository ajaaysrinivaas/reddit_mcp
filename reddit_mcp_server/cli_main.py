import argparse
import logging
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

    args = parser.parse_args()

    # Configure logging BEFORE importing/creating the server so startup logs are captured
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        stream=sys.stderr,
    )

    from reddit_mcp_server.server import create_mcp_server

    mcp = create_mcp_server()
    mcp.run(transport=args.transport)


if __name__ == "__main__":
    main()
