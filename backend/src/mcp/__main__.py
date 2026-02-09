#!/usr/bin/env python3
"""MCP Server for Todo Application"""

import asyncio
import sys
import os
from pathlib import Path

# Add the backend src directory to the path
sys.path.insert(0, str(Path(__file__).parent.parent))

from mcp.server import Server
from .server import mcp_server


async def main():
    """Run the MCP server"""
    async with mcp_server as server:
        print("MCP Server started...")
        await server.run()


if __name__ == "__main__":
    asyncio.run(main())