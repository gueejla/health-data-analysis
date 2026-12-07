from fastapi import APIRouter

from app.api.routes import status, users

api_router = APIRouter()
api_router.include_router(status.router)
api_router.include_router(users.router, prefix="/api/v1")
