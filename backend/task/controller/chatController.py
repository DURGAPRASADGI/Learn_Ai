from fastapi import FastAPI
from task.model.askQues import askQues
from task.service.chatService import getChatService
from task.model.GlobalResponse import response


app=FastAPI();

@app.post("/chat")
def chat(ask:askQues):
    result=getChatService(ask=ask)
    return response(status="201",success=True,data=result)
