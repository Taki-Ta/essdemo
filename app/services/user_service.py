import uuid
from app.schemas.user import UserCreate,UserRead

def create_user(user: UserCreate):
    # todo: save to db
    user=UserRead(id=uuid.uuid7(),username=user.username,email=user.email,password=user.password)
    return user

def list_users():
    return []