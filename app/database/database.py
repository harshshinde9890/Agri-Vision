from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from app.core.config import settings


# PostgreSQL database URL
DATABASE_URL = settings.database_url


# Create database engine
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
)


# Create database session
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)


# Base class for all database models
Base = declarative_base()


def get_db():
    """
    Create a database session for FastAPI requests.
    """

    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()