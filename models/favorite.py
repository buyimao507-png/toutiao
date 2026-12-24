from datetime import datetime
from typing import Optional

from sqlalchemy import UniqueConstraint, Index, Integer, String, ForeignKey, DateTime, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
        default=func.now(),
        nullable=False,
        comment="创建时间",
    )


class Favorite(Base):
    """收藏表（与线上 MySQL favorite 表结构一致）。"""
    __tablename__ = "favorite"

    __table_args__ = (
        UniqueConstraint("user_id", "news_id", name="user_news_unique"),
        Index("fk_favorite_news_idx", "news_id"),
        Index("fk_favorite_user_idx", "user_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="收藏ID")
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("user.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False, comment="用户ID",
    )
    news_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("news.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False, comment="新闻ID",
    )

    def __repr__(self):
        return f"<favorite(id={self.id}, user_id={self.user_id}, news_id={self.news_id})>"
