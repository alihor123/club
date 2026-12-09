import asyncio

from httpx import ASGITransport, AsyncClient

from club_platform.app import create_app
import club_platform.app as app_module


class FakeConnection:
    def __enter__(self) -> "FakeConnection":
        return self

    def __exit__(self, exc_type: object, exc: object, traceback: object) -> None:
        return None

    def execute(self, statement: object) -> None:
        return None


class FakeEngine:
    def connect(self) -> FakeConnection:
        return FakeConnection()


def test_health_endpoint_checks_database(monkeypatch) -> None:
    monkeypatch.setattr(app_module, "get_engine", FakeEngine)

    async def get_health_response():
        async with AsyncClient(
            transport=ASGITransport(app=create_app()),
            base_url="http://testserver",
        ) as client:
            return await client.get("/health")

    response = asyncio.run(get_health_response())

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ok"}
