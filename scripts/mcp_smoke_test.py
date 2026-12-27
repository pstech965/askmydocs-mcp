"""Day 7: talk to the server exactly like an MCP client would (over stdio)."""
import asyncio
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from app.config import ROOT

async def main() ->None:
    params = StdioServerParameters(
        command=sys.executable, args=[str(ROOT / "run_server.py")]
        
    )
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = (await session.list_tools()).tools
            print("Tools:", [t.name for t in tools])
            result = await session.call_tool(
                "search_documents", {"query": "what is MCP?", "top_k": 2}
            )
            print (result.content[0].text[:500])
            
if __name__ == "__main__":
    asyncio.run(main())