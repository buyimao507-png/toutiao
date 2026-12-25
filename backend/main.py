from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config.settings import CORS_ORIGINS, ALLOW_DB_OFFLINE
from config.db_config import check_db_health, get_db_status
from routers import news, users, favorite, history, search, comment, ai, notification
from utils.exception_handler import register_exceptions_handlers

@asynccontextmanager
async def lifespan(app: FastAPI):
    if ALLOW_DB_OFFLINE:
        await check_db_health()
    yield


app = FastAPI(
    title="头条新闻 API",
    version="1.1.0",
    description="头条新闻前后端项目接口文档：新闻浏览、搜索、评论点赞、收藏、历史、AI 问答与消息通知。",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_exceptions_handlers(app)


@app.get("/", tags=["health"])
async def root():
    return {"message": "Hello World"}


@app.get("/health", tags=["health"])
async def health():
    db_status = "connected" if await check_db_health() else "disconnected"
    return {"code": 200, "message": "ok", "data": {"status": "healthy", "db": db_status}}


app.include_router(news.router)
app.include_router(users.router)
app.include_router(favorite.router)
app.include_router(history.router)
app.include_router(search.router)
app.include_router(comment.router)
app.include_router(ai.router)
app.include_router(notification.router)
