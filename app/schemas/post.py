from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.post import PostStatus


class PostBase(BaseModel):
    title: str
    slug: str
    content: str
    status: PostStatus = PostStatus.DRAFT

class PostCreate(PostBase):
    author_id: int

class PostUpdate(BaseModel):
    title: str | None = None
    slug: str | None = None
    content: str | None = None
    status: PostStatus | None = None

class PostResponse(PostBase):
    id: int
    author_id: int
    published_at: datetime | None = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
