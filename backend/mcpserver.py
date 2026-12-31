from mcp.server import MCPServer

mcp=MCPServer("Demo")

@mcp.tool(description="add two numbers")
def add(a:int,b:int):
    return a+b;

app=mcp.streamable_http_app()