from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlmodel import Session

from app.database import get_session

app = FastAPI(
    title="Health Data Analysis API",
    description="Backend API for health data analysis.",
    version="0.1.0",
)


@app.get("/", tags=["status"])
def read_root() -> dict[str, str]:
    return {"name": "health-data-analysis-api", "status": "ok"}


@app.get("/health", tags=["status"])
def read_health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/health/database", tags=["status"])
def read_database_health(session: Session = Depends(get_session)) -> dict[str, str]:
    try:
        session.execute(text("SELECT 1"))
    except SQLAlchemyError as exc:
        raise HTTPException(
            status_code=503,
            detail="Database connection failed",
        ) from exc

    return {"status": "ok", "database": "connected"}
