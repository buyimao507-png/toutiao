from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, ConfigDict


class NewsItemBase(BaseModel):
    """统一的新闻条目响应模型（camelCase 别名）。"""
    id: int
    title: str
    description: Optional[str] = None
    image: Optional[str] = None
    author: Optional[str] = None
    category_id: int = Field(alias="categoryId")
    views: int
    publish_time: Optional[datetime] = Field(None, alias="publishTime")
    model_config = ConfigDict(
        from_attributes=True,
        populate_by_name=True,
    )


class NewsDetailResponse(NewsItemBase):
    content: Optional[str] = None
    related_news: list[NewsItemBase] = Field(default_factory=list, alias="relatedNews")
