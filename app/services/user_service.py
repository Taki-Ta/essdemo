import uuid

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.querybuild import QueryBuild, Relation
from app.schemas.user import UserCreate, UserModify


def create_user(db:Session,user: UserCreate):
    exist_user=db.scalar(
        select(User).where(User.username==user.username)
    )
    if exist_user is not None:
        raise HTTPException(
            400,"用户名已存在"
        )
    new_user = User(
          username=user.username,
          email=user.email,
          password_hash=user.password,
    )
    try:

        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        return new_user
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            400,"用户名已存在"
        )

def list_users(qb: QueryBuild, db: Session):
    statement = select(User)

    if qb is not None and qb.field is not None and qb.value is not None:
        column = getattr(User, qb.field)

        if qb.relation == Relation.LIKE:
            statement = statement.where(column.contains(qb.value))
        else:
            statement = statement.where(column == qb.value)

    statement = (
        statement
        .order_by(User.id)
        .offset(qb.offset)
        .limit(qb.limit)
    )

    return list(db.scalars(statement).all())

def modify_user(user: UserModify, db: Session):
    existing_user = db.get(User, user.id)
    if existing_user is None:
        raise HTTPException(
            status_code=404,
            detail="用户不存在",
        )

    username_owner = db.scalar(
        select(User).where(
            User.username == user.username,
            User.id != user.id,
        )
    )
    if username_owner is not None:
        raise HTTPException(
            status_code=409,
            detail="用户名已存在",
        )

    existing_user.username = user.username
    existing_user.email = user.email

    try:
        db.commit()
        db.refresh(existing_user)
        return existing_user
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="用户名已存在",
        ) from exc

def delete_user(id:uuid.UUID,db:Session):
    exist_user=db.get(User,id)
    if exist_user is None:
        raise HTTPException(
            404,"用户不存在"
        )
    try:
        db.delete(exist_user)
        db.commit()
        return exist_user
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            500,"删除失败"
        ) 
