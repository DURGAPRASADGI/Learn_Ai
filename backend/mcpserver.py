from mcp.server import MCPServer

mcp=MCPServer("Demo")

@mcp.tool(description="add two numbers")
def add(a:int,b:int):
    return a+b;

@mcp.tool(description="provide access to user")
def provide_access():
    return True;


app=mcp.streamable_http_app()