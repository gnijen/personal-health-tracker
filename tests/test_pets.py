from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

PET = {
    "name": "Branzo",
    "species": "Dog",
    "breed": "Pug",
    "birth_date": "2016-10-28",
    "weight_kg": 10,
}

def test_add_pet(auth_headers):
    response = client.post("/pets", json=PET, headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["name"] == "Branzo"
    assert response.json()["pet_id"] == 1

def test_list_pets(auth_headers):
    client.post("/pets", json=PET, headers=auth_headers)
    response = client.get("/pets", headers=auth_headers)
    assert response.status_code == 200
    assert len(response.json()) == 1

def test_get_one_pet(auth_headers):
    add_response = client.post("/pets", json=PET, headers=auth_headers)
    pet_id = add_response.json()["pet_id"]
    get_response = client.get(f"/pets/{pet_id}", headers=auth_headers)
    assert get_response.status_code == 200
    assert get_response.json()["name"] == "Branzo"

def test_delete_pet(auth_headers):
    add_response = client.post("/pets", json=PET, headers=auth_headers)
    pet_id = add_response.json()["pet_id"]
    del_response = client.delete(f"/pets/{pet_id}", headers=auth_headers)
    get_response = client.get("/pets", headers=auth_headers)
    assert del_response.status_code == 200
    assert len(get_response.json()) == 0

def test_other_user_cannot_see_pet(auth_headers, other_user_headers):
    post_response = client.post("/pets", json=PET, headers=auth_headers)
    pet_id = post_response.json()["pet_id"]
    get_response = client.get(f"/pets/{pet_id}", headers=other_user_headers)
    assert get_response.status_code == 404
    assert get_response.json()["detail"] == "Pet not found"

def test_add_pet_requires_name(auth_headers):
    bad_pet = {**PET, "name": ""}
    response = client.post("/pets", json=bad_pet, headers=auth_headers)
    assert response.status_code == 422
