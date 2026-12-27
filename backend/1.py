from fastapi import FastAPI,UploadFile,File
from pydantic import BaseModel
import psycopg
from typing import Any
import openai
import json
import chromadb
import uuid
import utill

llm_model="gpt-4.1-mini";
api_key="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"
openai_client=openai.OpenAI(api_key=api_key)
api=FastAPI();

def dbCon():
    con=psycopg.connect(host="localhost",port=5432,dbname="postgres",user="postgres",password="root")
    return con;

class Student(BaseModel):
    name:str
    password:str

class Response(BaseModel):
    status:int
    success:bool
    data:Any
    
    @staticmethod
    def get(status:int,success:bool,data:Any):
        return Response(status=status,success=success,data=data)
    
    def apiResponse(self):
        return {"status":self.status,"success":self.success,"data":self.data}
       
    
   
        
        
    

@api.get("/name")
def getName():
   
    return Response.get(201,
       True,
        "data was inserted")

@api.post("/signup")
def reg(student:Student):
    conn=dbCon();
    cur=conn.cursor();
    cur.execute("""
                insert into students (user_name,password) values(%s,%s)
                """,(student.name,student.password))
    print("data inserted")
    conn.commit();
    cur.close();
    conn.close();
    
    result=Response(
    status=201,
    success=True,
    data="data was inserted"
)

    
    return result.apiResponse()

class AskData(BaseModel):
    question:str

@api.post("/ask")
def openAiAsk(req:AskData):
    ai_response=  openai_client.responses.create(model=llm_model,input=req.question)
    result=ai_response.output_text
    return result

@api.post("/ask-json")
def openAiAskJson(req:AskData):
    prompt=f"""
          Question: {req.question}
          answer give below json format only don't include markdown and codeBlocks inside json
          {{
              "shortAnswer":"",
              "keyPoints":[],
              example:""
              
          }}
    """
    ai_response=openai_client.responses.create(model=llm_model,input=prompt)
    json_response=json.loads(ai_response.output_text)
    return json_response;
    
    

@api.post("/chat")
def openAiChat(req:AskData):
    con=dbCon()
    cur=con.cursor()
    
    prompt_msg={
        "role":"system",
        "content":"""
    You are a professional sales agent for Software School.

    Software School provides software and IT courses for job seekers and freshers.

    Contact:
    Phone: 9023452213
    Email: softwareschool@co

    Available courses:

    1. ReactJs
    Technology: HTML, CSS, JavaScript, Tailwind CSS, Bootstrap, ReactJs
    Model: Recorded sessions
    Demo: https://so.reactjs.demo.co
    Syllabus: https://so.reactjs.syllabus.co

    2. Gen AI
    Technology: GenAI, Agent AI, LangChain, LangGraph, RAG, Vector Database
    Model: Live sessions
    Demo: https://so.genai.demo.co
    Syllabus: https://so.genai.syllabus.co

    SALES RULES:

    1. Identify which course the user is interested in.
    2. Classify the lead:
       - cold: Just exploring.
       - warm: Showing interest and asking questions.
       - hot: Seriously considering purchasing.
       - ready to pay: Explicitly ready to purchase.

    3. preferred_slot_time:
       Only provide a date in dd-mm-yyyy format if the user
       explicitly agrees to purchase or requests a purchase slot.
       Otherwise use an empty string.

    4. user_mobile_number:
       Collect the mobile number only when the user is ready
       to purchase.
       Otherwise use an empty string.

    5. human_support:
       true if the user requests human assistance.
       Otherwise false.

    6. Never invent user details.
    7. Answer politely and naturally in the message field.
    8. Return only valid JSON. Do not include Markdown or explanations.

    REQUIRED JSON STRUCTURE:

    {{
        "course": "ReactJs",
        "score": "cold",
        "message": "Your response here",
        "preferred_slot_time": "",
        "user_mobile_number": "",
        "human_support": false
    }}

    IMPORTANT:
    - course must be ReactJs, Gen AI, or Unknown.
    - score must be cold, warm, hot, or ready to pay.
    - human_support must be a boolean, not a string.
    - preferred_slot_time must be a string.
    - user_mobile_number must be a string.
    """
    }
        
    messages =[]
    messages.append(prompt_msg)
    cur.execute("""
                select user_role,message from chat_messages
                """)
    history =cur.fetchall()
    print(history)
    for his in history:
         messages.append({"role":his[0],"content":his[1]})
    messages.append({"role":"user","content":req.question})
    cur.execute("""
                insert into chat_messages(user_role,message) values(%s,%s)
                """,("user",req.question))
    
    ai_response=openai_client.chat.completions.create(model=llm_model,messages=messages)
    json_response=json.loads(ai_response.choices[0].message.content)
    
    cur.execute("""
                    insert into chat_messages(user_role,message) values(%s,%s)
                    """,("assistant",json_response["message"]))
    con.commit()
    cur.close()
    con.close()
 
    return json_response

chroma_client=chromadb.PersistentClient("./chromadb")
chroma_collection=chroma_client.get_or_create_collection(name="courses")

@api.get("/add-embed")
def get_courses():
    courses_data = [
        "Softwareschool genai course is 8 to 10 weeks long",
        "gen ai course covers prompt engineering, RAG, AI agents, Langchain",
        "Reactjs is recorded classes, online",
        "reactjs covers html, css, bootstrap, js, reactjs",
        "springboot is recorded classes and online only",
        "springboot covers java, mysql, springboot, few aws concpets"
    ]
    response=[]
    ids=[]
    documents=[]
    embeddings=[]
    for data in courses_data:
        vector=openai_client.embeddings.create(model="text-embedding-3-small",input=data)
        ids.append(str(uuid.uuid4()))
        documents.append(data)
        embeddings.append(vector.data[0].embedding)
        chroma_collection.add(ids=ids,documents=documents,embeddings=embeddings)
        response.append({"data":data,"vector":vector})
    return response

@api.post("/chat-with-embed")
def chat_with_embed(req:AskData):
    vectors=openai_client.embeddings.create(model="text-embedding-3-small",input=req.question)
    vectors=vectors.data[0].embedding;
    result=chroma_collection.query(query_embeddings=[vectors],n_results=1)
    return result;
    
@api.post("/file")
def read_file_data(file:UploadFile=File(...)):
    fileData=""
    extractData=utill.read_pdf(file)
    fileData=utill.chunk(extractData)
    return fileData

@api.get("/scrap")
def scrap():
    url= "https://jsonplaceholder.typicode.com/posts/1" #"https://www.softwareschool.co/"
    result=utill.scarp_web(url);
    return {"data":result}
    