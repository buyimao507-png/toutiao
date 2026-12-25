# 从SQLAlchemy扩展模块导入异步数据库相关类
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

from config.settings import ASYNC_DATABASE_URL, DEBUG_MODE, _connect_args, ALLOW_DB_OFFLINE

# 全局数据库可用性标志
DB_AVAILABLE = False

async def _check_db():
    global DB_AVAILABLE
    if ALLOW_DB_OFFLINE:
        try:
            async with async_engine.connect() as c:
                await c.execute(__import__("sqlalchemy").text("SELECT 1"))
            DB_AVAILABLE = True
        except Exception:
            DB_AVAILABLE = False
    else:
        DB_AVAILABLE = True

# 创建异步数据库引擎
async_engine = create_async_engine(
    ASYNC_DATABASE_URL,
    echo=DEBUG_MODE,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,
    pool_recycle=300,
    connect_args=_{"ssl": ssl_ctx},
)

# import ssl
# from sqlalchemy.ext.asyncio import create_async_engine

# ssl_ctx = ssl.create_default_context()
# ssl_ctx.check_hostname = True
# ssl_ctx.verify_mode = ssl.CERT_REQUIRED

# engine = create_async_engine(
#     database_url,
#     connect_args=,
#     pool_pre_ping=True,
# )


async_session = async_sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    expire_on_commit=False,
)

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
        finally:
            await session.close()

def get_db_status():
    return "connected" if DB_AVAILABLE else "disconnected"
