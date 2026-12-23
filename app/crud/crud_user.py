from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.crud.security import hash_password
from app.models import User
from app.schemas import UserCreate, UserUpdate


def get_user_by_id(user_id: int, session: Session):
    stmt = select(User).where(
        User.id == user_id,
        User.deleted_at.is_(None))

    user = session.scalar(stmt)

    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

def get_user_by_email(email: str, session: Session):
    stmt = select(User).where(
        func.lower(User.email) == email.lower(),
        User.deleted_at.is_(None))
    user = session.scalar(stmt)

    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


def get_user_by_username(username: str, session: Session):
    stmt = select(User).where(
        func.lower(User.username) == username.lower(),
        User.deleted_at.is_(None))
    user = session.scalar(stmt)

    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

def get_users(session: Session, skip: int = 0, limit: int = 100):
    stmt = (select(User)
            .where(User.deleted_at.is_(None))
            .offset(skip)
            .limit(limit))
    users = list(session.scalars(stmt).all())
    return users


def create_user(user: UserCreate, session: Session):
    existing_user = session.scalar(
        select(User).where(
            (func.lower(User.email) == user.email.lower())
            | (func.lower(User.username) == user.username.lower())
        )
    )
    if existing_user:
        raise HTTPException(
            status_code=409, detail="Email or username already registered"
        )
    user_data = user.model_dump()
    raw_password = user_data.pop("password")
    new_user = User(
        **user_data,
        password_hash=hash_password(raw_password)
    )
    session.add(new_user)
    session.commit()
    session.refresh(new_user)
    return new_user

def update_user(user_id: int, session: Session, user: UserUpdate):
    user_db = get_user_by_id(user_id, session)
    update_data = user.model_dump(exclude_unset=True)

    if "password" in update_data:
        raw_password = update_data.pop("password")
        user_db.password_hash = hash_password(raw_password)
    for k,v in update_data.items():
        setattr(user_db, k, v)

    session.commit()
    session.refresh(user_db)
    return user_db

def soft_delete_user(user_id: int, session: Session):
    user_db = get_user_by_id(user_id, session)

    user_db.deleted_at = func.now()
    session.commit()

