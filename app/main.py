"""
MAIN: FastAPI Application
-------------------------
Точка входа. Подключает роутеры, инициализирует БД.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database.base import Base, engine
from app.models import user, product  # noqa: регистрируем модели
from app.routers import auth_router, product_router

# Создаём таблицы (в продакшне — через Alembic миграции)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="MVP Backend",
    description="Auth + Products. MVC-архитектура, готово к микросервисам.",
    version="1.0.0",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # В продакшне — список конкретных доменов
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Роутеры
app.include_router(auth_router.router)
app.include_router(product_router.router)


@app.get("/", tags=["Health"])
def root():
    return {"status": "ok", "version": "1.0.0"}


@app.get("/health", tags=["Health"])
def health():
    return {"status": "healthy"}
