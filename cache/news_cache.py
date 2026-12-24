# 新闻相关的缓存方法：新闻分类与新闻列表
from typing import List, Dict, Any, Optional

from config.cache_conf import delete_cache_prefix, get_json_cache, set_cache

CATEGORIES_PREFIX = "news:categories"
NEWS_LIST_PREFIX = "news_list"


def _categories_key(skip: int, limit: int) -> str:
    return f"{CATEGORIES_PREFIX}:{skip}:{limit}"


def _news_list_key(category_id: Optional[int], page: int, size: int) -> str:
    category_part = category_id if category_id is not None else "all"
    return f"{NEWS_LIST_PREFIX}:{category_part}:{page}:{size}"


async def set_cache_categories(data: List[Dict[str, Any]], skip: int = 0, limit: int = 100, expire: int = 7200):
    return await set_cache(_categories_key(skip, limit), data, expire)


async def get_cached_categories(skip: int = 0, limit: int = 100):
    return await get_json_cache(_categories_key(skip, limit))


async def set_cache_news_list(
    category_id: Optional[int],
    page: int,
    size: int,
    news_list: List[Dict[str, Any]],
    expire: int = 1800,
):
    return await set_cache(_news_list_key(category_id, page, size), news_list, expire)


async def get_cache_news_list(category_id: Optional[int], page: int, size: int):
    return await get_json_cache(_news_list_key(category_id, page, size))


async def invalidate_categories():
    return await delete_cache_prefix(CATEGORIES_PREFIX)


async def invalidate_news_lists():
    return await delete_cache_prefix(NEWS_LIST_PREFIX)
