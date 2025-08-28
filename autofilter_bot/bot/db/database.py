from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import declarative_base
from ..config import DATABASE_URL

# A little hack to make sure we use the right async driver
if DATABASE_URL.startswith("postgresql://"):
    async_db_url = DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://")
elif DATABASE_URL.startswith("sqlite:///"):
    async_db_url = DATABASE_URL.replace("sqlite:///", "sqlite+aiosqlite:///")
else:
    async_db_url = DATABASE_URL


engine = create_async_engine(async_db_url)
async_session_maker = async_sessionmaker(engine, expire_on_commit=False)
Base = declarative_base()


async def get_db() -> AsyncSession:
    async with async_session_maker() as session:
        yield session
