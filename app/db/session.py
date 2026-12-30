import os

# Generator — A generic type hint for functions that use yield
from collections.abc import Generator

# create_engine — Function that constructs the SQLAlchemy Engine and its underlying connection pool.
from sqlalchemy import create_engine

from dotenv import load_dotenv
from sqlalchemy import create_engine

from sqlalchemy.orm import Session, sessionmaker

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL is not set in the environment or .env file.")

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False,
)

def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Session = Session primarily refers to a set period of time dedicated to an activity, meeting, or continuous digital interaction
# sessionmaker = sessionmaker is a factory function that creates and configures new Session objects each time you call it
from sqlalchemy.orm import Session, sessionmaker

# Imports our cached settings loader so we can read database_url and debug from .env.
from app.core.config import get_settings

settings =  get_settings()

engine = create_engine(
    # settings.database_url (or settings.DATABASE_URL) is a configuration variable holding the database connection string passed into SQLAlchemy's create_engine().
    settings.database_url,
    pool_pre_ping = True,
    echo = settings.debug,
)

SessionLocal = sessionmaker(
    bind = engine,

# autoflush=False — Prevents SQLAlchemy from automatically pushing pending Python object changes to PostgreSQL before every SELECT query
    autoflush = False,
    expire_on_commit = False,
)

def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        # yield db — Pauses get_db() and hands db to the FastAPI route handler.
        yield db
    finally:
        db.close()

