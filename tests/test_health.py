from fastapi.testclient import TestClient
import main

client = TestClient(main.app)


def test_health_ok():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ok"}


def test_health_returns_503_when_database_down(monkeypatch):
    def broken_check():
        raise Exception("database is down")

    monkeypatch.setattr(main, "check_database", broken_check)

    response = client.get("/health")
    assert response.status_code == 503
    assert response.json() == {"status": "error", "database": "unreachable"}