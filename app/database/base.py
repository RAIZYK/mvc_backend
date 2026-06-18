"""
Database configuration and session management.
Ready for microservice extraction — each service gets its own engine.
"""
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from typing import Generator

DATABASE_URL = "sqlite:///./app.db"  # Swap to PostgreSQL per microservice

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},  # SQLite only
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db() -> Generator:
    """Dependency injection для FastAPI — даёт сессию и закрывает её."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
