from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_signup_creates_user():
    new_user = {"first_name": "Nijen", "email": "nijen@test.com", "password": "secret123"}
    response = client.post("/signup", json=new_user)
    assert response.status_code == 200
    assert response.json()["email"] == "nijen@test.com"

def test_signup_duplicate_email_fails():
    new_user = {"first_name": "Nijen", "email": "nijen@test.com", "password": "secret123"}
    client.post("/signup", json=new_user)

    response = client.post("/signup", json=new_user)

    assert response.status_code == 400
    assert response.json()["detail"] == "Email already registered"

def test_login_success_returns_token():
    new_user = {"first_name": "Nijen", "email": "nijen@test.com","password":"secret123"}
    client.post("/signup", json=new_user)

    response = client.post("/login", json={"email":"nijen@test.com", "password":"secret123"})

    assert response.status_code == 200
    assert "access_token" in response.json()

def test_login_wrong_password_fails():
    new_user = {"first_name": "Nijen", "email": "nijen@test.com","password":"secret123"}
    client.post("/signup", json=new_user)
    
    response = client.post("/login", json={"email":"nijen@test.com", "password":"wrongpass"})

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"

