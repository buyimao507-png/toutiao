from typing import Optional

from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from crud import news, news_cache
from config.db_config import get_db
from schemas.base import NewsDetailResponse, NewsItemBase
from utils.auth import get_optional_user
from utils.response import success_response

router = APIRouter(prefix="/api/news", tags=["news"])


@router.get("/categories")
async def get_categories(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
):
    categories = await news_cache.get_categories(db, skip=skip, limit=limit)
    return success_response(message="获取新闻分类成功", data=categories)


@router.get("/list")
async def get_news_list(
    category_id: int = Query(default=..., alias="categoryId", ge=1),
    page: int = Query(1, ge=1),
    page_size: int = Query(default=10, alias="pageSize", ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    offset = (page - 1) * page_size
    news_list = await news_cache.get_news_list(db, category_id, offset, page_size)
    total = await news.get_news_count(db, category_id)
    has_more = page * page_size < total
    return success_response(
        message="获取新闻列表成功",
        data={
            "list": [NewsItemBase.model_validate(item) for item in news_list],
            "total": total,
            "hasMore": has_more,
        },
    )


@router.get("/detail", response_model=None)
async def get_news_detail(
    news_id: int = Query(default=..., alias="id", ge=1),
    db: AsyncSession = Depends(get_db),
    user=Depends(get_optional_user),
):
    # 浏览量 +1，并直接返回更新后的数值
    views_res = await news.increase_news_views(db, news_id)
    if not views_res:
        raise HTTPException(status_code=404, detail="新闻不存在")
    news_detail, related_news = await news.get_news_detail_with_related(db, news_id)
    if not news_detail:
        raise HTTPException(status_code=404, detail="新闻不存在")
    # 同步记录登录用户浏览历史（按 user+news 去重）
    if user:
        from crud.history import add_new_history
        await add_new_history(db, user.id, news_id)
    return success_response(
        message="success",
        data=NewsDetailResponse.model_validate({
            **news_detail,
            "relatedNews": related_news,
        }),
    )
