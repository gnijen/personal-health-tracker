import os
from dotenv import load_dotenv
import pytest

load_dotenv()

test_url = os.getenv("TEST_DATABASE_URL")
if not test_url:
    raise RuntimeError("TEST_DATABASE_URL is not set — refusing to run tests against a real database")

os.environ["DATABASE_URL"] = test_url

if "test" not in os.environ["DATABASE_URL"]:
    raise RuntimeError("DATABASE_URL does not look like a test database - refusing to wipe it out.")

@pytest.fixture(autouse=True)
def clean_database():
    from storage import get_connection
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("TRUNCATE users, medications, labs, pets RESTART IDENTITY CASCADE")
    conn.commit()
    conn.close()
    yield

@pytest.fixture
def auth_headers():
    from fastapi.testclient import TestClient
    from main import app
    client = TestClient(app)
    user = {"first_name": "Nijen", "email": "nijen@test.com", "password": "secret123"}
    client.post("/signup", json=user)
    response = client.post("/login", json={"email": user["email"], "password": user["password"]})
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

@pytest.fixture
def other_user_headers():
    from fastapi.testclient import TestClient
    from main import app
    client = TestClient(app)
    user = {"first_name": "Bijen", "email":"bijen@test.com", "password": "bsecret123"}
    client.post("/signup", json=user)
    response = client.post("/login", json={"email": user["email"], "password": user["password"]})
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
