from llama_index.core import SimpleDirectoryReader
from llama_index.core import VectorStoreIndex
from llama_index.llms.openai import OpenAI
import os
import json
from dotenv import load_dotenv
from task.model.askQues import askQues
from task.Repsoitory.chatRepository import getData
from task.Repsoitory.chatRepository import saveMessage
from task.model.chatResponse import chatResponse
from task.prompt.sales_prompt import getPrompt

load_dotenv();
API_KEY=os.getenv("openai_api_key")
OPENAI_LLM=os.getenv("llm_model")

def getChatService(ask:askQues):
    readFileContent=SimpleDirectoryReader("data").load_data();
    index=VectorStoreIndex.from_documents(documents=readFileContent);
    openai_llm=OpenAI(model=OPENAI_LLM,api_key=API_KEY)
    query_engine=index.as_query_engine(llm=openai_llm)
    result=getData();
    saveMessage(ask=ask);
    result.append(chatResponse(role=ask.role,message=ask.content))
    prompt=getPrompt(ask=ask)
    aiResponse=query_engine.query(prompt)
    response=json.loads(aiResponse.response)
    saveMessage(ask=askQues(role="system",content=response["message"]))
    result.append(chatResponse(role="system",message=response["message"]))
    return result;
    
    