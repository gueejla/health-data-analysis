from fastapi import FastAPI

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
