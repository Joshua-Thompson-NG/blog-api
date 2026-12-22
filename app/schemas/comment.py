from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models import Comment


class CommentCreate(BaseModel):
    post_id: int
    user_id: int
    body: str

class CommentUpdate(BaseModel):
    body: str | None = None

class CommentResponse(BaseModel):
    id:int
    post_id:int
    user_id:int
    body:str
    created_at:datetime
    updated_at:datetime

    model_config = ConfigDict(from_attributes=True)