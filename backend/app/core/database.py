import os

from sqlmodel import create_engine

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg://healthdatauser:123456@localhost:5432/healthdatadb",
)

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
