from os import getenv as os_getenv
from contextlib import asynccontextmanager
from typing import AsyncGenerator, Any

from dotenv import load_dotenv, find_dotenv
from fastapi import FastAPI
from sqlalchemy.ext.asyncio import create_async_engine, AsyncEngine, async_sessionmaker

from src.constants import PROJECT_ROOT
from src.databases.cfg import database
from src.logger import LoggerConf

load_dotenv(find_dotenv(".env.test"))


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, Any]:
    async_engine: AsyncEngine = create_async_engine(
        url=database.DSN,
        pool_size=int(os_getenv("MAX_POOL_SIZE", 5)),
        max_overflow=int(os_getenv("MAX_OVERFLOW", 10)),
        pool_timeout=int(os_getenv("POOL_TIMEOUT", 25)),
        pool_recycle=int(os_getenv("POOL_RECYCLE", 200)),
        echo=False
    )
    app.state.db_session_factory = async_sessionmaker(async_engine)  # type: ignore

    logger: LoggerConf = LoggerConf(logs_dir_path=PROJECT_ROOT)
    app.state.logger = logger  # noqa
    logger.info(message="Сервис успешно включен")

    yield

    await async_engine.dispose()
    logger.info(message="Сервис выключен")
