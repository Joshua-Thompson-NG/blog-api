from fastapi import APIRouter, status

from app.crud import get_comment_by_id, soft_delete_comment, update_comment
from app.dependencies import SessionDep
from app.schemas import CommentResponse, CommentUpdate

router = APIRouter()

@router.get("/{comment_id}", response_model=CommentResponse)
def get_comment_by_id_endpoint(comment_id: int, session: SessionDep):
    return get_comment_by_id(comment_id=comment_id, session=session)

@router.patch("/{comment_id}", response_model=CommentResponse)
def update_comment_endpoint(
    comment_id: int, comment: CommentUpdate, session: SessionDep
):
    return update_comment(comment_id=comment_id, session=session, comment=comment)

@router.delete("/{comment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_comment_endpoint(comment_id: int, session: SessionDep):
    soft_delete_comment(comment_id=comment_id, session=session)
    return None

