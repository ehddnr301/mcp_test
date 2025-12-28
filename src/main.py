"""
Governance MCP Server Main Entry Point
"""
import asyncio
# Import the FastMCP instance
from src.mcp_server.instance import mcp

# Import modules to ensure tools/resources/prompts are registered
import src.mcp_server.tools.contract_tools
import src.mcp_server.resources.contract_resources
import src.mcp_server.prompts.contract_prompts

def main():
    """Run the MCP server."""
    # Default to SSE transport for remote access and decoupled testing
    mcp.run(transport="sse")

if __name__ == "__main__":
    main()
