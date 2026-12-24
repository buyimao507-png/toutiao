from typing import Optional

from pydantic import BaseModel, Field, ConfigDict


class NotificationItemResponse(BaseModel):
    id: int
    title: str
    content: str
    notify_type: str = Field(alias="notifyType")
    is_read: bool = Field(alias="isRead")
    created_at: str = Field(alias="createdAt")
    model_config = ConfigDict(populate_by_name=True)


class NotificationCreateRequest(BaseModel):
    user_id: int = Field(..., alias="userId", ge=1)
    title: str = Field(..., min_length=1, max_length=100)
    content: str = Field(..., min_length=1)
    notify_type: str = Field("system", alias="notifyType", max_length=30)
    model_config = ConfigDict(populate_by_name=True)
