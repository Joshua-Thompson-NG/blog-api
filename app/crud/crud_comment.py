from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Comment, Post, User
from app.schemas import CommentCreate, CommentUpdate


def get_comment_by_id(comment_id:int, session: Session):
    stmt = (select(Comment).
            where(Comment.id == comment_id,
                  Comment.deleted_at.is_(None)))
    comment = session.scalar(stmt)

    if not comment:
        raise HTTPException(status_code=404, detail="Comment not found")
    return comment

def get_comments_by_post(
        post_id:int,
        session:Session,
        skip:int = 0,
        limit: int = 100,
):
    post_stmt = select(Post.id).where(
        Post.id == post_id,
        Post.deleted_at.is_(None),
        )
    if not session.scalar(post_stmt):
        raise HTTPException(status_code=404, detail="Post not found")

    stmt = (
        select(Comment)
        .where(
            Comment.post_id == post_id,
            Comment.deleted_at.is_(None),
        )
        .order_by(Comment.created_at.asc())
        .offset(skip)
        .limit(limit)
    )
    return list(session.scalars(stmt).all())

def create_comment(comment: CommentCreate, session: Session):
    user = session.scalar(
        select(User).where(User.id == comment.user_id, User.deleted_at.is_(None))
    )
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    post_stmt = select(Post.id).where(
        Post.id == comment.post_id,
        Post.deleted_at.is_(None),
    )
    if not session.scalar(post_stmt):
        raise HTTPException(status_code=404, detail="Post not found")

    new_comment = Comment(**comment.model_dump())
    session.add(new_comment)
    session.commit()
    session.refresh(new_comment)
    return new_comment


def update_comment(comment_id: int, session: Session, comment: CommentUpdate):
    comment_db = get_comment_by_id(comment_id, session)

    for k, v in comment.model_dump(exclude_unset=True).items():
        setattr(comment_db, k, v)

    session.commit()
    session.refresh(comment_db)
    return comment_db


def soft_delete_comment(comment_id: int, session: Session):
    comment_db = get_comment_by_id(comment_id, session)

    comment_db.deleted_at = func.now()
    session.commit()