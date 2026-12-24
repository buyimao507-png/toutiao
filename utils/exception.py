import traceback

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from starlette import status
from starlette.exceptions import HTTPException as StarletteHTTPException

from config.settings import DEBUG_MODE

logger = __import__("logging").getLogger(__name__)


def _debug_data(request: Request, exc: Exception):
    if not DEBUG_MODE:
        return None
    return {
        "error_type": type(exc).__name__,
        "error_detail": str(exc),
        "traceback": traceback.format_exc(),
        "path": str(request.url),
    }


async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"code": exc.status_code, "message": exc.detail, "data": None},
    )


async def starlette_http_exception_handler(request: Request, exc: StarletteHTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"code": exc.status_code, "message": str(exc.detail), "data": None},
    )


async def validation_exception_handler(request: Request, exc: RequestValidationError):
    messages = []
    for err in exc.errors():
        loc = ".".join(str(x) for x in err.get("loc", []) if x != "body")
        messages.append(f"{loc}: {err.get('msg')}" if loc else str(err.get("msg")))
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "code": 422,
            "message": "；".join(messages) or "请求参数错误",
            "data": _debug_data(request, exc),
        },
    )


async def integrity_error_handler(request: Request, exc: IntegrityError):
    error_msg = str(exc.orig)
    logger.warning("数据库完整性错误: %s", error_msg)
    if "username_UNIQUE" in error_msg:
        detail = "用户名已存在"
    elif "phone_UNIQUE" in error_msg:
        detail = "手机号已被使用"
    elif "user_news_unique" in error_msg:
        detail = "已收藏该新闻"
    elif "FOREIGN KEY" in error_msg:
        detail = "关联数据不存在"
    else:
        detail = "数据约束冲突，请检查输入"
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={
            "code": 400,
            "message": detail,
            "data": _debug_data(request, exc),
        },
    )


async def sqlalchemy_error_handler(request: Request, exc: SQLAlchemyError):
    logger.exception("数据库操作失败: %s", exc)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "code": 500,
            "message": "数据库操作失败，请稍后重试",
            "data": _debug_data(request, exc),
        },
    )


async def general_exception_handler(request: Request, exc: Exception):
    logger.exception("服务器内部错误: %s", exc)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "code": 500,
            "message": "服务器内部错误",
            "data": _debug_data(request, exc),
        },
    )
