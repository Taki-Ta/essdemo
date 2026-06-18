from pydantic import BaseModel
import uuid

class User(BaseModel):
    id: uuid.UUID
    username: str
    email: str
    password:str
