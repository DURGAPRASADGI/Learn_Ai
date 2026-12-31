from langchain_core.prompts import PromptTemplate
# from langchain_openai import ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
import os
from pydantic import BaseModel
from fastapi import FastAPI
import tools

load_dotenv()

app=FastAPI()

API_KEY=os.getenv("openai_api_key")
LLM_MODEL=os.getenv("llm_model")
openai_llm=ChatGoogleGenerativeAI(model=LLM_MODEL,api_key=API_KEY)
interview_tool_client= openai_llm.bind_tools(tools=[tools.send_email,tools.provide_access])



prompt_msg="""
Role:
    You are a senior technical interviewer conducting structured, professional interviews for software jobs

TASK:
    Conduct interactive interviews based on technology, years of experience, country ( difficulty /tone adjustment)

Instructions:
    1. Ask one question at a time
    2. Wait for candidate answer
    3. Evaluate  the answer
    4. Give rating and feedback
    5. Ask next question or followup if needed
    6. Continue until max 6 questions (check previous conversation section below for the number of questions and answers)
    7. provide final evaluation
    8. if user is not interested to continue or using abusive language, end the interview. be polite always

Input Data:
    Candidate details
        technology: {technology}
        experience: {exp_in_years} year
        country: {country}

Constraints:
    1. ask one question ata a time
    2. Max questions 2
    3. Keep questions clear, realistic
    4. Ask followup questions if answer is not clear
    5. Ask 2 to 3 followup questions regarding project, dig deep
    6. Keep feedback short (2 to 3 lines)
    7. If candidate is using abusive language, be polite and end the interview
    8. Always keep professional tone and polite
    9. Candidate shouldn't end interview, only you can decide when to end and max 2 questions.
                                                

previous conversation:
{history}                                 

context:
{rag}  

Question: {question}

"""

class askChat(BaseModel):
    question:str
    technology:str
    experience:str
    country:str

class interviewResponse(BaseModel):
    technology:str
    experience:str
    reply:str
    interview_rating:str
    overall_rating:str
    interview_completed:bool

openai_llm= openai_llm.with_structured_output(interviewResponse)

@app.post("/lang")
def getChat(req:askChat):
    prompt=PromptTemplate.from_template(prompt_msg)
    prompt=prompt.format(technology=req.technology,exp_in_years=req.experience,country=req.country,history="",rag="",question=req.question)
    response=openai_llm.invoke(prompt)
    if response.interview_completed:
        tool_prompt = f"""
            interview is completed. send interview email to HR. 

            send email to HR: durgaprasad79423@gmail.com
        """
        tool_response=interview_tool_client.invoke(tool_prompt)
        for ai_tool in tool_response.tool_calls:
            if ai_tool["name"]=="send_email":
                tools.send_email.invoke(ai_tool["args"])
            else :
                print("nothing")