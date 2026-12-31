from langchain.tools import tool

@tool(description="this tool use after interview completed")
def send_email(subject:str,body:str,email:str):
    print(subject)
    print(body)
    print(email)

@tool(description="this tool use after interview completed")
def provide_access():
    print("provide access to user")