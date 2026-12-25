from typing import Optional

from fastapi.encoders import jsonable_encoder
from sqlalchemy import select, func, update
from sqlalchemy.ext.asyncio import AsyncSession

from cache.news_cache import (
    get_cached_categories,
    set_cache_categories,
    get_cache_news_list,
    set_cache_news_list,
    invalidate_news_lists,
)
from models.news import Category, News
from schemas.base import NewsItemBase


async def get_categories(db: AsyncSession, skip: int = 0, limit: int = 100):
    cached_categories = await get_cached_categories(skip, limit)
    if cached_categories:
        return cached_categories
    stmt = select(Category).order_by(Category.sort_order).offset(skip).limit(limit)
    result = await db.execute(stmt)
    categories = result.scalars().all()
    if categories:
        await set_cache_categories(jsonable_encoder(categories), skip, limit)
    return categories


async def get_news_list(db: AsyncSession, category_id: int, skip: int = 0, limit: int = 10):
    page = skip // limit + 1
    cache_list = await get_cache_news_list(category_id, page, limit)
    if cache_list:
        return cache_list
    stmt = select(News).where(News.category_id == category_id).order_by(News.publish_time.desc()).offset(skip).limit(limit)
    result = await db.execute(stmt)
    news_list = result.scalars().all()
    if news_list:
        news_data = [NewsItemBase.model_validate(item).model_dump(mode="json", by_alias=True) for item in news_list]
        await set_cache_news_list(category_id, page, limit, news_data)
        return news_data
    return []


async def get_news_count(db: AsyncSession, category_id: int):
    stmt = select(func.count(News.id)).where(News.category_id == category_id)
    result = await db.execute(stmt)
    return result.scalar_one()


async def get_news_detail(db: AsyncSession, news_id: int):
    stmt = select(News).where(News.id == news_id)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def increase_news_views(db: AsyncSession, news_id: int):
    stmt = update(News).where(News.id == news_id).values(views=News.views + 1)
    result = await db.execute(stmt)
    await db.commit()
    if result.rowcount > 0:
        await invalidate_news_lists()
    return result.rowcount > 0


async def get_related_news(db: AsyncSession, news_id: int, category_id: int, limit: int = 5):
    stmt = (
        select(News)
        .where(News.category_id == category_id, News.id != news_id)
        .order_by(News.views.desc(), News.publish_time.desc())
        .limit(limit)
    )
    result = await db.execute(stmt)
    return [NewsItemBase.model_validate(item).model_dump(mode="json", by_alias=True) for item in result.scalars().all()]
