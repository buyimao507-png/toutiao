# 从SQLAlchemy扩展模块导入异步数据库相关类
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

from config.settings import ASYNC_DATABASE_URL, DEBUG_MODE

# 创建异步数据库引擎，用于管理数据库连接池
async_engine = create_async_engine(
    ASYNC_DATABASE_URL,
    echo=DEBUG_MODE,  # 仅在调试模式下输出SQL日志
    pool_size=10,
    max_overflow=20,
)

# 创建异步会话工厂，用于生成数据库会话对象
async_session = async_sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


# 定义FastAPI依赖注入函数，用于获取数据库会话
async def get_db():
    async with async_session() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
