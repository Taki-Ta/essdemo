from pydantic import BaseModel
import uuid
    
    
class UserCreate(BaseModel):
    username: str
    email: str
    password:str
    
class UserRead(BaseModel):
    id: uuid.UUID
    username: str
    email: str

class UserModify(BaseModel):
    id:uuid.UUID
    username:str
    email:str