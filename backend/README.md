# Backend API

The backend is a FastAPI application managed with [uv](https://docs.astral.sh/uv/).

## Windows development

Install uv, then run these commands from the `backend` directory in PowerShell:

```powershell
uv sync
uv run fastapi dev app/main.py --host 127.0.0.1 --port 8080
```

The API is available at <http://localhost:8080>. Interactive API documentation is at
<http://localhost:8080/docs>.

Run the tests with:

```powershell
uv run pytest
```

## Linux deployment with Docker

Build and run the container from the `backend` directory:

```sh
docker build -t health-data-analysis-api .
docker run --rm -p 8080:8080 health-data-analysis-api
```

The container listens on port 8080. The `/health` endpoint can be used for a basic
health check.
