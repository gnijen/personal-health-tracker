from fastapi.testclient import TestClient
import main
import logging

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

def test_requests_are_logged(caplog):
    with caplog.at_level(logging.INFO, logger="health_tracker"):
        client.get("/health")
    assert "method=GET path=/health status=200" in caplog.text


def test_token_is_never_logged(caplog, auth_headers):
    token = auth_headers["Authorization"].split()[1]
    with caplog.at_level(logging.INFO, logger="health_tracker"):
        client.get("/medications", headers=auth_headers)
    assert "path=/medications" in caplog.text
    assert token not in caplog.text