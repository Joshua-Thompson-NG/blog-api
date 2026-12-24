from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Post, User
from app.models.post import PostStatus
from app.schemas import PostCreate, PostUpdate


def get_post_by_id(post_id:int, session: Session):
    stmt = select(Post).where(Post.id == post_id, Post.deleted_at.is_(None))
    post = session.scalar(stmt)

    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    return post

def get_post_by_slug(slug: str, session: Session):
    stmt = select(Post).where(
        func.lower(Post.slug) == slug.lower(),
        Post.deleted_at.is_(None)
    )
    post = session.scalar(stmt)

    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    return post

def get_posts(
    session: Session,
    status: PostStatus | None = None,
    author_id: int | None = None,
    skip: int = 0,
    limit: int = 100,
):
    stmt = select(Post).where(Post.deleted_at.is_(None))

    if status is not None:
        stmt = stmt.where(Post.status == status)
    if author_id is not None:
        stmt = stmt.where(Post.author_id == author_id)

    stmt = stmt.order_by(Post.created_at.desc()).offset(skip).limit(limit)
    return list(session.scalars(stmt).all())

def create_post(post: PostCreate, session: Session):
    author = session.scalar(
        select(User).where(User.id == post.author_id, User.deleted_at.is_(None))
    )
    if not author:
        raise HTTPException(status_code=404, detail="Author not found")

    existing_slug = session.scalar(
        select(Post).where(func.lower(Post.slug) == post.slug.lower())
    )
    if existing_slug:
        raise HTTPException(status_code=409, detail="Slug already exists")
    new_post = Post(**post.model_dump())

    if new_post.status == PostStatus.PUBLISHED:
        new_post.published_at = func.now()
        
    session.add(new_post)
    session.commit()
    session.refresh(new_post)
    return new_post

def update_post(post_id:int, session: Session, post: PostUpdate):
    post_db = get_post_by_id(post_id,session)
    update_data = post.model_dump(exclude_unset=True)

    if "slug" in update_data and update_data["slug"].lower() != post_db.slug.lower():
        existing_slug = session.scalar(
            select(Post).where(func.lower(Post.slug) == update_data["slug"].lower())
        )
        if existing_slug:
            raise HTTPException(status_code=409, detail="Slug already exists")

    if "status" in update_data:
        new_status = update_data["status"]
        if new_status == PostStatus.PUBLISHED and post_db.published_at is None:
            post_db.published_at = func.now()

    for k,v in update_data.items():
        setattr(post_db, k, v)

    session.commit()
    session.refresh(post_db)
    return post_db

def soft_delete_post(post_id: int, session:Session):
    post_db = get_post_by_id(post_id,session)

    post_db.deleted_at = func.now()
    session.commit()

