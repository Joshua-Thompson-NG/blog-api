from fastapi import APIRouter, Query, status

from app.crud import (
    create_user,
    get_posts,
    get_user_by_id,
    get_users,
    soft_delete_user,
    update_user,
)
from app.dependencies import SessionDep
from app.schemas import PostResponse, UserCreate, UserResponse, UserUpdate

router = APIRouter()

@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user_endpoint(user: UserCreate, session: SessionDep):
    return create_user(user=user, session=session)

@router.get("/", response_model=list[UserResponse])
def get_users_endpoints(
    session: SessionDep,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
):
    return get_users(session=session, skip=skip, limit=limit)


@router.get("/{user_id}", response_model=UserResponse)
def get_user_endpoint(user_id: int, session: SessionDep):
    return get_user_by_id(user_id=user_id, session=session)

@router.get("/{user_id}/posts", response_model=list[PostResponse])
def get_user_posts_endpoint(
    user_id: int,
    session: SessionDep,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
):
    return get_posts(session=session, author_id=user_id, skip=skip, limit=limit)

@router.patch("/{user_id}", response_model=UserResponse)
def update_user_endpoint(user_id:int, user:UserUpdate, session:SessionDep):
    return update_user(user_id=user_id, session=session, user=user)

@router.delete("/{user_id}",status_code=status.HTTP_204_NO_CONTENT)
def delete_user_endpoint(user_id:int, session:SessionDep):
    soft_delete_user(user_id=user_id, session=session)
    return None

