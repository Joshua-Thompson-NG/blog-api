from fastapi import APIRouter, Query, status

from app.crud import (
    create_comment,
    create_post,
    get_comments_by_post,
    get_post_by_id,
    get_post_by_slug,
    get_posts,
    soft_delete_post,
    update_post,
)
from app.dependencies import SessionDep
from app.models.post import PostStatus
from app.schemas import (
    CommentCreate,
    CommentResponse,
    PostCreate,
    PostResponse,
    PostUpdate,
)

router = APIRouter()

@router.post("/", response_model=PostResponse, status_code=status.HTTP_201_CREATED)
def create_post_endpoint(post: PostCreate, session: SessionDep):
    return create_post(post=post, session=session)

@router.post(
    "/{post_id}/comments",
    response_model=CommentResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_comment_endpoint(
    post_id: int, comment: CommentCreate, session: SessionDep
):
    if comment.post_id != post_id:
        comment.post_id = post_id
    return create_comment(
        comment=comment,
        session=session,
    )

@router.get("/", response_model=list[PostResponse])
def get_posts_endpoint(
    session: SessionDep,
    status: PostStatus | None = None,
    author_id: int | None = None,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
):
    return get_posts(
        session=session,
        status=status,
        author_id=author_id,
        skip=skip,
        limit=limit,
    )

@router.get("/{post_id}", response_model=PostResponse)
def get_post_by_id_endpoint(post_id: int, session: SessionDep):
    return get_post_by_id(post_id=post_id, session=session)

@router.get("/slug/{slug}", response_model=PostResponse)
def get_post_by_slug_endpoint(slug: str, session: SessionDep):
    return get_post_by_slug(slug=slug, session=session)

@router.get("/{post_id}/comments", response_model=list[CommentResponse])
def get_post_comments_endpoint(
    post_id: int,
    session: SessionDep,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
):
    return get_comments_by_post(
        post_id=post_id, session=session, skip=skip, limit=limit
    )

@router.patch("/{post_id}", response_model=PostResponse)
def update_post_endpoint(post_id: int, post: PostUpdate, session: SessionDep):
    return update_post(post_id=post_id, session=session, post=post)

@router.delete("/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post_endpoint(post_id: int, session: SessionDep):
    soft_delete_post(post_id=post_id, session=session)
    return None




