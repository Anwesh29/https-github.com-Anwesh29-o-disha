"""
Database configuration and session management for async SQLAlchemy.
"""

from typing import AsyncIterator
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import declarative_base

from config import settings

# Create async engine with connection pooling and health checks
# Pool configuration is environment-aware (dev: 5+10, prod: 20+30)
engine: AsyncEngine = create_async_engine(
    settings.get_async_database_url(),
    echo=settings.DEBUG,  # SQL logging in development
    pool_pre_ping=True,  # Verify connections before using
    pool_size=settings.DB_POOL_SIZE,  # Concurrent connections (5 for dev, 20 for prod)
    max_overflow=settings.DB_MAX_OVERFLOW,  # Overflow connections (10 for dev, 30 for prod)
    pool_recycle=settings.DB_POOL_RECYCLE,  # Recycle connections every hour (prevents stale connections)
    pool_timeout=settings.DB_POOL_TIMEOUT,  # Timeout for acquiring connection from pool
)

# Create session factory
# expire_on_commit=False prevents implicit IO after commits in async context
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)

# Create declarative base for ORM models
Base = declarative_base()


# Database dependency for FastAPI
async def get_db() -> AsyncIterator[AsyncSession]:
    """
    Dependency that provides a database session for each request.
    Ensures session is properly closed after use.
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()


# Lifespan management functions
async def init_db() -> None:
    """
    Initialize database on application startup.
    Table creation is handled by Alembic migrations.
    """
    # Placeholder for future startup tasks
    # In development, you might want to create tables here:
    # async with engine.begin() as conn:
    #     await conn.run_sync(Base.metadata.create_all)
    pass


async def close_db() -> None:
    """
    Close database connections on application shutdown.
    """
    await engine.dispose()

