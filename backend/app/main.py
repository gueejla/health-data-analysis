from datetime import UTC, datetime

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api.main import api_router
from app.core.exceptions import APIError

app = FastAPI(
    title="Your Health Your Data API",
    description="Backend API for Your Health Your Data.",
    version="0.1.0",
)
app.include_router(api_router)


@app.exception_handler(APIError)
async def handle_api_error(request: Request, exc: APIError) -> JSONResponse:
    timestamp = datetime.now(UTC).isoformat().replace("+00:00", "Z")
    body = {
        "timestamp": timestamp,
        "status": exc.status_code,
        "error": exc.error,
        "message": exc.message,
    }
    if exc.field_errors is not None:
        body["fieldErrors"] = exc.field_errors
    return JSONResponse(status_code=exc.status_code, content=body)
