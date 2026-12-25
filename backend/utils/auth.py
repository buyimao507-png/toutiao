from fastapi import Header, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from starlette import status

from config.db_config import get_db
from crud import users


async def get_current_user(
    authorization: str | None = Header(default=None, alias="Authorization"),
    db: AsyncSession = Depends(get_db),
):
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="请先登录"
        )
    auth = authorization.strip()
    if auth.lower().startswith("bearer "):
        token = auth[7:].strip()
    else:
        token = auth
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="无效的令牌或者已经过期的令牌"
        )
    user = await users.get_user_by_token(db, token)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="无效的令牌或者已经过期的令牌"
        )
    return user


async def get_optional_user(
    authorization: str | None = Header(default=None, alias="Authorization"),
    db: AsyncSession = Depends(get_db),
):
    """可选登录：未携带或携带无效 token 时返回 None，不阻塞接口。"""
    if not authorization:
        return None
    auth = authorization.strip()
    token = auth[7:].strip() if auth.lower().startswith("bearer ") else auth
    if not token:
        return None
    return await users.get_user_by_token(db, token)
