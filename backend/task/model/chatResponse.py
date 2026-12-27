from pydantic import BaseModel

class chatResponse(BaseModel):
    role:str
    message:str