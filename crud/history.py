from datetime import datetime

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from models.history import History
from models.news import News


async def add_new_history(db: AsyncSession, user_id: int, news_id: int):
    """按 (user_id, news_id) 去重：已存在则更新浏览时间，否则新增。"""
    stmt = select(History).where(History.user_id == user_id, History.news_id == news_id)
    result = await db.execute(stmt)
    history = result.scalar_one_or_none()
    if history:
        history.view_time = datetime.now()
    else:
        history = History(user_id=user_id, news_id=news_id, view_time=datetime.now())
        db.add(history)
    await db.commit()
    await db.refresh(history)
    return history


async def get_user_history_list(db: AsyncSession, user_id: int, page: int, page_size: int):
    count_query = select(func.count(History.id)).where(History.user_id == user_id)
    result = await db.execute(count_query)
    total = result.scalar_one() or 0

    offset = (page - 1) * page_size
    query = (
        select(
            News,
            History.view_time.label("history_time"),
            History.id.label("history_id"),
        )
        .join(History, History.news_id == News.id)
        .where(History.user_id == user_id)
        .order_by(History.view_time.desc())
        .offset(offset)
        .limit(page_size)
    )
    result = await db.execute(query)
    return result.all(), total


async def remove_history(db: AsyncSession, user_id: int, history_id: int):
    stmt = delete(History).where(History.user_id == user_id, History.id == history_id)
    result = await db.execute(stmt)
    await db.commit()
    return result.rowcount > 0


async def remove_all_history(db: AsyncSession, user_id: int):
    stmt = delete(History).where(History.user_id == user_id)
    result = await db.execute(stmt)
    await db.commit()
    return result.rowcount or 0
