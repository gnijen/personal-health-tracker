from fastapi.testclient import TestClient
from main import app
from storage import get_connection

client = TestClient(app)

PET = {"name": "Bruno", "species": "Dog", "breed": "Golden Retriever",
       "birth_date": "2021-04-12", "weight_kg": 30.5}

PET_MED = {"medication_name": "Apoquel", "dosage": "16mg",
           "instructions": "Once daily with food", "last_refill_date": "2026-12-01",
           "days_per_supply": 30, "refills_remaining": 2}


def create_pet(headers):
    response = client.post("/pets", json=PET, headers=headers)
    assert response.status_code == 200
    return response.json()["pet_id"]


def test_add_and_list_pet_medication(auth_headers):
    pet_id = create_pet(auth_headers)

    add_response = client.post(f"/pets/{pet_id}/medications", json=PET_MED, headers=auth_headers)
    assert add_response.status_code == 200
    assert add_response.json()["pet_id"] == pet_id

    list_response = client.get(f"/pets/{pet_id}/medications", headers=auth_headers)
    names = [med["medication_name"] for med in list_response.json()]
    assert names == ["Apoquel"]


def test_pet_medication_not_in_user_medications(auth_headers):
    pet_id = create_pet(auth_headers)
    client.post(f"/pets/{pet_id}/medications", json=PET_MED, headers=auth_headers)

    response = client.get("/medications", headers=auth_headers)
    names = [med["medication_name"] for med in response.json()]
    assert "Apoquel" not in names


def test_other_user_cannot_add_or_list_pet_medications(auth_headers, other_user_headers):
    pet_id = create_pet(auth_headers)

    add_response = client.post(f"/pets/{pet_id}/medications", json=PET_MED, headers=other_user_headers)
    assert add_response.status_code == 404

    list_response = client.get(f"/pets/{pet_id}/medications", headers=other_user_headers)
    assert list_response.status_code == 404


def test_deleting_pet_deletes_its_medications(auth_headers):
    pet_id = create_pet(auth_headers)
    client.post(f"/pets/{pet_id}/medications", json=PET_MED, headers=auth_headers)

    client.delete(f"/pets/{pet_id}", headers=auth_headers)

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM medications WHERE pet_id = %s", (pet_id,))
    count = cursor.fetchone()[0]
    conn.close()
    assert count == 0


def test_pet_alert_mentions_vet_when_no_refills(auth_headers):
    pet_id = create_pet(auth_headers)
    no_refills = {**PET_MED, "refills_remaining": 0}

    response = client.post(f"/pets/{pet_id}/medications", json=no_refills, headers=auth_headers)
    assert "vet" in response.json()["alert_message"]