import asyncio, os
from dotenv import load_dotenv
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

load_dotenv()
URL = os.getenv("MCP_URL", "http://127.0.0.1:8000/mcp")
# TOKEN = os.environ["MCP_AUTH_TOKEN"] #token is gone. For a server in open mode
TOKEN = os.getenv("MCP_AUTH_TOKEN")
headers = {"Authorization": f"Bearer {TOKEN}"} if TOKEN else {}

async def main():
    headers = {"Authorization": f"Bearer {TOKEN}"}
    async with streamablehttp_client(URL, headers=headers) as (r, w, _):
        async with ClientSession(r, w) as s:
            await s.initialize()
            print("tools:", [t.name for t in (await s.list_tools()).tools])
            res = await s.call_tool("search_documents", {"query": "what is MCP?", "top_k": 2})
            print(res.content[0].text[:300])

asyncio.run(main())