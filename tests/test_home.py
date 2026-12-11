from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_home_returns_200():
    response = client.get("/")
    assert response.status_code == 200

def test_home_message():
    response = client.get("/")
    assert response.json() == {"message": "Health tracker API is running"}