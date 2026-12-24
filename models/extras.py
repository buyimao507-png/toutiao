from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, ForeignKey, Index, Integer, String, Text, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column

from models.base import Base
from models.news import News
from models.users import User


class Comment(Base):
    __tablename__ = "comment"
    __table_args__ = (
        Index("fk_comment_news_idx", "news_id"),
        Index("fk_comment_user_idx", "user_id"),
        Index("idx_comment_created_at", "created_at"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="评论ID")
    news_id: Mapped[int] = mapped_column(Integer, ForeignKey(News.id, ondelete="CASCADE"), nullable=False, comment="新闻ID")
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey(User.id, ondelete="CASCADE"), nullable=False, comment="用户ID")
    parent_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("comment.id", ondelete="CASCADE"), nullable=True, comment="父评论ID")
    content: Mapped[str] = mapped_column(Text, nullable=False, comment="评论内容")
    likes: Mapped[int] = mapped_column(Integer, nullable=False, default=0, comment="点赞数")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, server_default=func.now(), nullable=False, comment="评论时间")


class CommentLike(Base):
    __tablename__ = "comment_like"
    __table_args__ = (UniqueConstraint("comment_id", "user_id", name="comment_like_unique"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="点赞ID")
    comment_id: Mapped[int] = mapped_column(Integer, ForeignKey(Comment.id, ondelete="CASCADE"), nullable=False, comment="评论ID")
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey(User.id, ondelete="CASCADE"), nullable=False, comment="用户ID")


class SearchHistory(Base):
    __tablename__ = "search_history"
    __table_args__ = (Index("fk_search_user_idx", "user_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="搜索历史ID")
    user_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey(User.id, ondelete="CASCADE"), nullable=True, comment="用户ID")
    keyword: Mapped[str] = mapped_column(String(100), nullable=False, comment="关键词")
    searched_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, server_default=func.now(), nullable=False, comment="搜索时间")


class Notification(Base):
    __tablename__ = "notification"
    __table_args__ = (Index("idx_notification_user", "user_id", "is_read"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="通知ID")
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey(User.id, ondelete="CASCADE"), nullable=False, comment="用户ID")
    title: Mapped[str] = mapped_column(String(100), nullable=False, comment="标题")
    content: Mapped[str] = mapped_column(Text, nullable=False, comment="内容")
    notify_type: Mapped[str] = mapped_column(String(30), nullable=False, default="system", comment="类型")
    is_read: Mapped[bool] = mapped_column(nullable=False, default=False, comment="是否已读")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, server_default=func.now(), nullable=False, comment="创建时间")


class AIChatRecord(Base):
    __tablename__ = "ai_chat"
    __table_args__ = (Index("fk_ai_chat_user_idx", "user_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="聊天记录ID")
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey(User.id, ondelete="CASCADE"), nullable=False, comment="用户ID")
    message: Mapped[str] = mapped_column(Text, nullable=False, comment="用户消息")
    response: Mapped[str] = mapped_column(Text, nullable=False, comment="AI回复")
