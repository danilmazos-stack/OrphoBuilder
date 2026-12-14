"""Точка входа для FastAPI, он создает приложение и пытается подготовить таблицы БД"""
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.api.routes import router
from app.db import models  # noqa: F401
from app.db.session import Base, engine

log = logging.getLogger("uvicorn.error")


@asynccontextmanager
async def lifespan(_app: FastAPI):
    try:
        Base.metadata.create_all(engine)
    except Exception as e:
        log.warning("База данных недоступна (%s). История работать не будет.", type(e).__name__)
    yield


app = FastAPI(title="Text Fixer API", lifespan=lifespan)
app.include_router(router)
