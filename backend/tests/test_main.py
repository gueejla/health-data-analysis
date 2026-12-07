from collections.abc import Generator

from fastapi.testclient import TestClient
from sqlalchemy.exc import SQLAlchemyError

from app.database import get_session
from app.main import app

client = TestClient(app)


def test_health_check() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_root_status() -> None:
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "name": "health-data-analysis-api",
        "status": "ok",
    }


def test_database_health_connected(monkeypatch) -> None:
    class ConnectedSession:
        def execute(self, statement) -> None:
            assert str(statement) == "SELECT 1"

    def override_session() -> Generator[ConnectedSession, None, None]:
        yield ConnectedSession()

    monkeypatch.setitem(app.dependency_overrides, get_session, override_session)

    response = client.get("/health/database")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "connected"}


def test_database_health_unavailable(monkeypatch) -> None:
    class DisconnectedSession:
        def execute(self, statement) -> None:
            raise SQLAlchemyError("connection refused")

    def override_session() -> Generator[DisconnectedSession, None, None]:
        yield DisconnectedSession()

    monkeypatch.setitem(app.dependency_overrides, get_session, override_session)

    response = client.get("/health/database")

    assert response.status_code == 503
    assert response.json() == {"detail": "Database connection failed"}
