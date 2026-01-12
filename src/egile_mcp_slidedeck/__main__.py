"""CLI entry point for running the MCP server."""

import sys
from egile_mcp_slidedeck.server import mcp

if __name__ == "__main__":
    mcp.run(transport="stdio")
