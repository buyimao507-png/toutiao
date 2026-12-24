from typing import Optional

from pydantic import BaseModel, Field, ConfigDict


class CommentCreateRequest(BaseModel):
    news_id: int = Field(..., alias="newsId", ge=1)
    content: str = Field(..., min_length=1, max_length=1000)
    parent_id: Optional[int] = Field(None, alias="parentId", ge=1)
    model_config = ConfigDict(populate_by_name=True)


class CommentItemResponse(BaseModel):
    id: int
    news_id: int = Field(alias="newsId")
    user_id: int = Field(alias="userId")
    parent_id: Optional[int] = Field(None, alias="parentId")
    username: str
    avatar: Optional[str] = None
    content: str
    likes: int
    liked: bool = False
    created_at: str = Field(alias="createdAt")
    model_config = ConfigDict(populate_by_name=True)
