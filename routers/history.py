from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from starlette import status

from config.db_config import get_db
from crud.history import get_user_history_list, add_new_history, remove_history, remove_all_history
from models.users import User
from schemas.history import HistoryAddRequest, HistoryListResponse, HistoryNewItemResponse
from utils.auth import get_current_user
from utils.response import success_response

router = APIRouter(prefix="/api/history", tags=["history"])


@router.post("/add")
async def add_history(
    data: HistoryAddRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    data = await add_new_history(db, user.id, data.newsId)
    return success_response(message="添加成功", data=data)


@router.get("/list")
async def get_history_list(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100, alias="pageSize"),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    rows, total = await get_user_history_list(db, user.id, page, page_size)
    has_more = total > page * page_size

    history_list = [
        HistoryNewItemResponse.model_validate({
            **news.__dict__,
            "view_time": view_time,
            "history_id": history_id,
        }) for news, view_time, history_id in rows
    ] if rows else []

    data = HistoryListResponse(list=history_list, total=total, hasMore=has_more)
    return success_response(data=data)


@router.delete("/delete/{history_id}")
async def delete_history(
    history_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    deleted = await remove_history(db, user.id, history_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="删除浏览记录失败")
    return success_response(message="删除成功")


@router.delete("/clear")
async def clear_history(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    count = await remove_all_history(db, user.id)
    return success_response(message=f"清空浏览记录{count}成功", data={"count": count})
