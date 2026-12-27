from pydantic import BaseModel
class askQues(BaseModel):
    role:str
    content:str