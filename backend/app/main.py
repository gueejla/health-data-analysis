from fastapi import FastAPI

from app.api.main import api_router

app = FastAPI(
    title="Health Data Analysis API",
    description="Backend API for health data analysis.",
    version="0.1.0",
)
app.include_router(api_router)
