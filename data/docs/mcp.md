# Model Context Protocol

The Model Context Protocol, or MCP, is an open standard that lets AI applications
connect to external tools and data sources through servers. An MCP server can expose
tools, resources and prompts.

Tools are functions the model can call, such as searching a knowledge base. Resources
are readable data the client can attach to a conversation. Prompts are reusable
templates the user can invoke.

MCP servers communicate over two main transports. The stdio transport runs the server as
a local subprocess and exchanges JSON-RPC messages over standard input and output, so a
stdio server must never print logs to stdout. The Streamable HTTP transport serves MCP
over a single HTTP endpoint and is used for remote servers.
