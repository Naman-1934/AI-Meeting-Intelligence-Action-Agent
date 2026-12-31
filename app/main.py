from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, status
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session


# Importing app/api/routes/auth.py file.
from app.api.routes.auth import router as auth_router


from app.db.session import engine, get_db
from app import db

# @asynccontextmanager lets you use Python's async with statement to automatically set up and clean up asynchronous resources.
@asynccontextmanager
async def lifespan(_app:FastAPI) -> AsyncIterator[None]:
    yield
    engine.dispose()

app = FastAPI(
    title="AI Meeting Intelligence Action Agent",
    version="0.1.0",
    lifespan=lifespan,
)

app.include_router(auth_router)

@app.get("/health", tags=["Health"])
def health_check(db:Annotated[Session, Depends(get_db)]) -> dict[str, str]:
    try:
        db.execute(text("SELECT 1"))
    except SQLAlchemyError as exc:
        raise HTTPException(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        detail="Database connection failed",
        ) from exc

    return {"status": "ok", "database": "connected"}