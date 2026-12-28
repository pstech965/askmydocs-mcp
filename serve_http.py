"""Day 10: remote MCP server (Streamable HTTP) protected by a bearer token."""
import hmac 
import os

import uvicorn
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

from app.server import mcp

# TOKEN = os.environ["MCP_AUTH_TOKEN"] #It was asking MCP token or key for everyone to add mcp server in calude
TOKEN = os.getenv("MCP_AUTH_TOKEN", "")

if not TOKEN and os.getenv("READ_ONLY", "0") != "1":
    raise SystemExit("Refusing to start without a token unless READ_ONLY=1")

class BearerAuth(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        sent = request.headers.get("authorization", "")
        if not hmac.compare_digest(sent, f"Bearer {TOKEN}"):
            return JSONResponse({"error": "unauthorized"}, status_code=401)
        return await call_next(request)
    
    
app = mcp.streamable_http_app() # MCP endpoint: /mcp
# app.add_middleware(BearerAuth) # asking every time token key fixed
if TOKEN:
    app.add_middleware(BearerAuth)

if __name__ == "__main__":
    uvicorn.run(app, host=os.getenv("HOST", "0.0.0.0"), port=int(os.getenv("PORT", "8000")))
