from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import delete, func, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from starlette import status

from config.db_config import get_db
from models.extras import Comment, CommentLike
from models.news import News
from models.users import User
from schemas.comment import CommentCreateRequest, CommentItemResponse
from utils.auth import get_current_user, get_optional_user
from utils.response import success_response

router = APIRouter(prefix="/api/comment", tags=["comment"])


def _to_response(row, liked_ids: set[int]) -> CommentItemResponse:
    comment, username, avatar = row
    return CommentItemResponse(
        id=comment.id,
        newsId=comment.news_id,
        userId=comment.user_id,
        parentId=comment.parent_id,
        username=username,
        avatar=avatar,
        content=comment.content,
        likes=comment.likes,
        liked=comment.id in liked_ids,
        createdAt=comment.created_at.isoformat() if comment.created_at else "",
    )


@router.get("/list")
async def list_comments(
    news_id: int = Query(..., alias="newsId", ge=1),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100, alias="pageSize"),
    user=Depends(get_optional_user),
    db: AsyncSession = Depends(get_db),
):
    total = (await db.execute(select(func.count(Comment.id)).where(Comment.news_id == news_id))).scalar_one()
    stmt = (
        select(Comment, User.username, User.avatar)
        .join(User, User.id == Comment.user_id)
        .where(Comment.news_id == news_id)
        .order_by(Comment.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    rows = (await db.execute(stmt)).all()
    liked_ids: set[int] = set()
    if user and rows:
        ids = [r[0].id for r in rows]
        liked_ids = set(
            (await db.execute(select(CommentLike.comment_id).where(CommentLike.user_id == user.id, CommentLike.comment_id.in_(ids))))
            .scalars().all()
        )
    return success_response(
        message="获取评论成功",
        data={
            "list": [_to_response(r, liked_ids).model_dump(by_alias=True) for r in rows],
            "total": total,
            "hasMore": page * page_size < total,
        },
    )


@router.post("/add")
async def add_comment(
    data: CommentCreateRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    exists = await db.execute(select(1).where(News.id == data.news_id))
    if exists.scalar_one_or_none() is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="新闻不存在")
    if data.parent_id:
        parent = await db.execute(select(Comment).where(Comment.id == data.parent_id, Comment.news_id == data.news_id))
        if parent.scalar_one_or_none() is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="父评论不存在")
    comment = Comment(
        news_id=data.news_id,
        user_id=user.id,
        parent_id=data.parent_id,
        content=data.content.strip(),
    )
    db.add(comment)
    await db.commit()
    await db.refresh(comment)
    return success_response(
        message="评论成功",
        data=CommentItemResponse(
            id=comment.id,
            newsId=comment.news_id,
            userId=comment.user_id,
            parentId=comment.parent_id,
            username=user.username,
            avatar=user.avatar,
            content=comment.content,
            likes=0,
            liked=False,
            createdAt=comment.created_at.isoformat() if comment.created_at else "",
        ).model_dump(by_alias=True),
    )


@router.delete("/delete/{comment_id}")
async def delete_comment(
    comment_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(delete(Comment).where(Comment.id == comment_id, Comment.user_id == user.id))
    await db.commit()
    if not result.rowcount:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="评论不存在或无权删除")
    return success_response(message="删除评论成功")


@router.post("/like/{comment_id}")
async def toggle_comment_like(
    comment_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    exists = await db.execute(select(1).where(Comment.id == comment_id))
    if exists.scalar_one_or_none() is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="评论不存在")
    like = (
        await db.execute(
            select(CommentLike).where(CommentLike.comment_id == comment_id, CommentLike.user_id == user.id)
        )
    ).scalar_one_or_none()
    if like:
        await db.delete(like)
        await db.execute(update(Comment).where(Comment.id == comment_id).values(likes=func.greatest(Comment.likes - 1, 0)))
        liked = False
    else:
        db.add(CommentLike(comment_id=comment_id, user_id=user.id))
        await db.execute(update(Comment).where(Comment.id == comment_id).values(likes=Comment.likes + 1))
        liked = True
    await db.commit()
    likes = (await db.execute(select(Comment.likes).where(Comment.id == comment_id))).scalar_one()
    return success_response(message="操作成功", data={"liked": liked, "likes": likes})
