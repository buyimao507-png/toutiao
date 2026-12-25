import ssl
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

from config.settings import ASYNC_DATABASE_URL, DEBUG_MODE, ALLOW_DB_OFFLINE

DB_AVAILABLE = False
_connect_args = {}

# 确保 TiDB Cloud 公网连接启用 TLS（若 _connect_args 已配置 ssl 可按需合并）
effective_connect_args = dict(_connect_args or {})
if "ssl" not in effective_connect_args or isinstance(effective_connect_args["ssl"], str):
    ssl_ctx = ssl.create_default_context()
    ssl_ctx.check_hostname = True
    ssl_ctx.verify_mode = ssl.CERT_REQUIRED
    effective_connect_args["ssl"] = ssl_ctx

async_engine = create_async_engine(
    ASYNC_DATABASE_URL,
    echo=DEBUG_MODE,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,
    pool_recycle=300,
    connect_args=effective_connect_args,
)

async_session = async_sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    expire_on_commit=False,
)

async def _check_db():
    global DB_AVAILABLE
    try:
        async with async_engine.connect() as c:
            await c.execute(text("SELECT 1"))
        DB_AVAILABLE = True
    except Exception:
        DB_AVAILABLE = False
        if not ALLOW_DB_OFFLINE:
            raise

async def get_db():
    if ALLOW_DB_OFFLINE and not DB_AVAILABLE:
        yield None
        return
    async with async_session() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise

def get_db_status():
    return "connected" if DB_AVAILABLE else "disconnected"
