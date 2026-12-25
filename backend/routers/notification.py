from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from config.db_config import get_db
from models.extras import Notification
from models.users import User
from schemas.notification import NotificationCreateRequest, NotificationItemResponse
from utils.auth import get_current_user
from utils.response import success_response

router = APIRouter(prefix="/api/notification", tags=["notification"])


def _to_response(n: Notification) -> dict:
    return NotificationItemResponse(
        id=n.id,
        title=n.title,
        content=n.content,
        notifyType=n.notify_type,
        isRead=bool(n.is_read),
        createdAt=n.created_at.isoformat() if n.created_at else "",
    ).model_dump(by_alias=True)


@router.get("/list")
async def list_notifications(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100, alias="pageSize"),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    total = (await db.execute(select(func.count(Notification.id)).where(Notification.user_id == user.id))).scalar_one()
    unread = (await db.execute(
        select(func.count(Notification.id)).where(Notification.user_id == user.id, Notification.is_read.is_(False))
    )).scalar_one()
    rows = (
        await db.execute(
            select(Notification)
            .where(Notification.user_id == user.id)
            .order_by(Notification.created_at.desc(), Notification.id.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
    ).scalars().all()
    return success_response(
        message="获取通知成功",
        data={
            "list": [_to_response(n) for n in rows],
            "total": total,
            "unread": unread,
            "hasMore": page * page_size < total,
        },
    )


@router.post("/read")
async def mark_read(
    notification_id: Optional[int] = Query(None, alias="id", ge=1),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    stmt = update(Notification).where(Notification.user_id == user.id, Notification.is_read.is_(False))
    if notification_id:
        stmt = stmt.where(Notification.id == notification_id)
    result = await db.execute(stmt.values(is_read=True))
    await db.commit()
    return success_response(message="已标记为已读", data={"count": result.rowcount or 0})


@router.post("/send")
async def send_notification(
    data: NotificationCreateRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    record = Notification(
        user_id=data.user_id,
        title=data.title,
        content=data.content,
        notify_type=data.notify_type,
    )
    db.add(record)
    await db.commit()
    await db.refresh(record)
    return success_response(message="发送通知成功", data=_to_response(record))
