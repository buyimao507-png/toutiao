"""全局 ORM 基类：仅提供 created_at 公共列，各表按需声明。"""
from datetime import datetime

from sqlalchemy import DateTime, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), default=func.now(),
        nullable=False, comment="创建时间",
    )
