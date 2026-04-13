from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from .config import setting


engine = create_async_engine(setting.DATABASE_URL, echo=True)

class Base(DeclarativeBase):
    pass

sessionlocal = async_sessionmaker(autocommit=False, autoflush=False,bind=engine, class_=AsyncSession , expire_on_commit=False)

async def get_db():
    async with sessionlocal() as session:
        yield session