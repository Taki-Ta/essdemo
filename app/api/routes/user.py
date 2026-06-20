from typing import Annotated
import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.querybuild import QueryBuild
from app.schemas.user import UserCreate, UserModify, UserRead
from app.services.user_service import create_user, list_users, modify_user,delete_user

router = APIRouter(prefix="/user")

DBSession=Annotated[Session,Depends(get_db)]


@router.post("",response_model=UserRead)
def user_new(user: UserCreate,db:DBSession):
    return create_user(db,user)

@router.get("", response_model=list[UserRead])
def list_user(
    db: DBSession,
    qb: QueryBuild = Depends(),
):
    return list_users(qb,db)


@router.put("", response_model=UserRead)
def user_modify(
    user: UserModify,
    db: DBSession,
):
    return modify_user(user, db)

@router.delete("", response_model=UserRead)
def user_delete(id:uuid.UUID,db:DBSession):
    return delete_user(id,db)
