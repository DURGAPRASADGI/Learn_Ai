import asyncio


from mcp import Client


async def server_calling():
    async with Client("http://localhost:8001/mcp") as client:
        print("conected...")
        list_tools=await client.list_tools()
        for tool in list_tools.tools:
            print(tool)
            print("==========")
        result=await client.call_tool("add",{"a":10,"b":20})
        print("======")
        print(result.content)
        for value in result.content:
            print(value.text)
        
        

asyncio.run(server_calling())