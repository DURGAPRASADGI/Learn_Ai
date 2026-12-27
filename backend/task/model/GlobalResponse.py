from pydantic import BaseModel
from typing import Any

class response(BaseModel):
    status: str
    success: bool
    data: Any