from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

MED = {
    "medication_name": "Amoxicillin",
    "dosage": "500mg",
    "instructions": "Twice daily",
    "last_refill_date": "2026-12-01",
    "days_per_supply": 30,
    "refills_remaining": 2,
}

def test_add_medication(auth_headers):
    response = client.post("/medications", json=MED, headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["medication_name"] == "Amoxicillin"

def test_list_medications(auth_headers):
    client.post("/medications", json=MED, headers=auth_headers)

    response = client.get("/medications", headers=auth_headers)

    assert response.status_code == 200
    assert len(response.json()) == 1

def test_medications_require_login():
    response = client.get("/medications")
    assert response.status_code == 401

def test_delete_medication(auth_headers):
    # Arrange: add a medicine and get its id from the POST's reply
    add_response = client.post("/medications", json=MED, headers=auth_headers)
    med_id = add_response.json()["medication_id"]

    # Act: delete it, and KEEP the delete's reply
    delete_response = client.delete(f"/medications/{med_id}", headers=auth_headers)

    # Assert: the delete succeeded...
    assert delete_response.status_code == 200
    # ...and the medicine is really gone
    list_response = client.get("/medications", headers=auth_headers)
    assert len(list_response.json()) == 0

def test_other_user_cannot_delete_medication(auth_headers):
    add_response = client.post("/medications", json=MED, headers=auth_headers)
    med_id = add_response.json()["medication_id"]

    new_user = {"first_name": "Bijen", "email": "bijen@test.com","password":"bsecret123"}
    client.post("/signup", json=new_user)

    login_response = client.post("/login", json={"email": new_user["email"], "password": new_user["password"]})

    token = login_response.json()["access_token"]

    other_user_headers = {"Authorization": f"Bearer {token}"}

    delete_response = client.delete(f"/medications/{med_id}", headers=other_user_headers )

    assert delete_response.status_code == 404

    list_response = client.get("/medications", headers=auth_headers)
    assert len(list_response.json()) == 1



def test_users_only_see_their_own_medications(auth_headers):
    client.post("/medications", json=MED, headers=auth_headers)
    
    new_user = {"first_name": "Bijen", "email": "bijen@test.com","password":"bsecret123"}
    client.post("/signup", json=new_user)

    login_response = client.post("/login", json={"email": new_user["email"], "password": new_user["password"]})

    token = login_response.json()["access_token"]

    other_user_headers = {"Authorization": f"Bearer {token}"}

    list_response = client.get("/medications", headers=other_user_headers)
    assert len(list_response.json()) == 0