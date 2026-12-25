from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from config.db_config import get_db
from models.extras import SearchHistory
from models.news import News
from schemas.base import NewsItemBase
from utils.auth import get_optional_user, get_current_user
from utils.response import success_response
from models.users import User

router = APIRouter(prefix="/api/search", tags=["search"])


@router.get("")
async def search_news(
    keyword: str = Query(..., min_length=1, max_length=100),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100, alias="pageSize"),
    request: Request = None,
    user=Depends(get_optional_user),
    db: AsyncSession = Depends(get_db),
):
    kw = keyword.strip()
    if not kw:
        return success_response(message="请输入搜索关键词", data={"list": [], "total": 0, "hasMore": False})
    pattern = f"%{kw}%"
    condition = or_(News.title.like(pattern), News.description.like(pattern), News.content.like(pattern))
    total = (await db.execute(select(func.count(News.id)).where(condition))).scalar_one()
    rows = (
        await db.execute(
            select(News).where(condition).order_by(News.publish_time.desc())
            .offset((page - 1) * page_size).limit(page_size)
        )
    ).scalars().all()

    # 记录搜索历史（登录用户关联 user_id，未登录记录匿名搜索）
    client_ip = request.client.host if request and request.client else None
    db.add(SearchHistory(user_id=user.id if user else None, keyword=kw[:100]))
    await db.commit()

    return success_response(
        message="搜索成功",
        data={
            "list": [NewsItemBase.model_validate(item).model_dump(by_alias=True) for item in rows],
            "total": total,
            "hasMore": page * page_size < total,
        },
    )


@router.get("/hot")
async def hot_keywords(limit: int = Query(10, ge=1, le=50), db: AsyncSession = Depends(get_db)):
    stmt = (
        select(SearchHistory.keyword, func.count(SearchHistory.id).label("count"))
        .group_by(SearchHistory.keyword)
        .order_by(func.count(SearchHistory.id).desc(), func.max(SearchHistory.searched_at).desc())
        .limit(limit)
    )
    rows = (await db.execute(stmt)).all()
    return success_response(
        message="获取热搜成功",
        data={"list": [{"keyword": r[0], "count": r[1]} for r in rows]},
    )


@router.get("/history")
async def search_history(
    user: User = Depends(get_current_user),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    stmt = (
        select(SearchHistory.keyword)
        .where(SearchHistory.user_id == user.id)
        .order_by(SearchHistory.searched_at.desc())
        .distinct()
        .limit(limit)
    )
    keywords = [r[0] for r in (await db.execute(stmt)).all()]
    return success_response(message="获取搜索历史成功", data={"list": keywords})


@router.delete("/history")
async def clear_search_history(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    from sqlalchemy import delete
    result = await db.execute(delete(SearchHistory).where(SearchHistory.user_id == user.id))
    await db.commit()
    return success_response(message="清空搜索历史成功", data={"count": result.rowcount or 0})
