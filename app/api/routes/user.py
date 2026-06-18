from fastapi import APIRouter
from app.schemas.user import UserCreate,UserRead
from app.services.user_service import create_user

router = APIRouter(prefix="/user")


@router.post("",response_model=UserRead)
def user_new(user: UserCreate):
    return create_user(user)
