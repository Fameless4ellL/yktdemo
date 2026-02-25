import asyncio
import logging
import uuid
from typing import Optional

from rq import Queue
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from redis import Redis
from task_service.domain.task import TaskNotFoundError
from task_service.infrastructure.config import settings
from task_service.infrastructure.repositories.task_repository import (
    SqlAlchemyTaskRepository,
)

logger = logging.getLogger(__name__)


def _make_session_factory() -> async_sessionmaker[AsyncSession]:
    """Create async session factory for RQ worker."""
    engine = create_async_engine(settings.database_url, pool_pre_ping=True)
    return async_sessionmaker(bind=engine, expire_on_commit=False, class_=AsyncSession)


# Global session factory (initialized once per worker process)
session_factory: Optional[async_sessionmaker[AsyncSession]] = None


def get_session_factory() -> async_sessionmaker[AsyncSession]:
    """Get or create session factory."""
    global session_factory
    if session_factory is None:
        session_factory = _make_session_factory()
    return session_factory


def process_task(task_id: str) -> None:
    """
    RQ job wrapper: runs async task processing.

    This is a synchronous wrapper that RQ can call,
    but it runs async code inside using asyncio.run()
    """
    asyncio.run(_process_task_async(task_id))


async def _process_task_async(task_id: str) -> None:
    """
    Actual async task processing logic.

    This is the same as ARQ version - fully async!
    """
    task_uuid = uuid.UUID(task_id)
    factory = get_session_factory()

    # First transaction: mark task as processing
    async with factory() as session:
        repo = SqlAlchemyTaskRepository(session)
        task = await repo.get_by_id(task_uuid)
        if task is None:
            logger.error("Task %s not found, skipping", task_id)
            raise TaskNotFoundError(task_uuid)

        try:
            task.start_processing()
            await repo.save(task)
        except Exception:
            logger.exception("Failed to mark task %s as processing", task_id)
            raise

    await asyncio.sleep(3)

    async with factory() as session:
        repo = SqlAlchemyTaskRepository(session)
        task = await repo.get_by_id(task_uuid)
        if task is None:
            logger.error("Task %s disappeared during processing", task_id)
            return

        task.process()
        await repo.save(task)
        logger.info("Task %s finished with status=%s", task_id, task.status)


def get_redis_connection() -> Redis:
    """Create Redis connection for RQ."""
    url_parts = settings.redis_url.replace("redis://", "").split("/")
    host_port = url_parts[0].split(":")
    host = host_port[0]
    port = int(host_port[1]) if len(host_port) > 1 else 6379
    db = int(url_parts[1]) if len(url_parts) > 1 else 0

    return Redis(host=host, port=port, db=db, decode_responses=True)


async def enqueue_task(task_id: uuid.UUID) -> None:
    queue.enqueue(process_task, str(task_id), job_timeout=60)


redis_conn = get_redis_connection()
queue = Queue(connection=redis_conn)
