from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

LAB = {
    "test_name": "Vitamin D",
    "value": 22.5,
    "test_date": "2026-12-01",
    "reference_low": 30.0,
    "reference_high": 100.0,
    "doctor_notes": "Low, start supplement",
}


def test_add_lab(auth_headers):
    response = client.post("/labs", json=LAB, headers=auth_headers)

    assert response.status_code == 200

    assert response.json()["test_name"] == "Vitamin D"


def test_list_labs(auth_headers):
    client.post("/labs", json=LAB, headers=auth_headers)

    current_labs = client.get("/labs", headers=auth_headers)

    assert current_labs.status_code == 200
    assert len(current_labs.json()) == 1

def test_delete_lab(auth_headers):
    post_response = client.post("/labs", json=LAB, headers=auth_headers)
    assert post_response.status_code == 200
    lab_id = post_response.json()["lab_id"]

    delete_response = client.delete(f"/labs/{lab_id}", headers=auth_headers)
    assert delete_response.status_code == 200

    response = client.get("/labs", headers=auth_headers)
    ids = [lab["lab_id"] for lab in response.json()]
    assert lab_id not in ids


def test_other_user_cannot_delete_lab(auth_headers, other_user_headers):
    post_response = client.post("/labs", json=LAB, headers=auth_headers)
    assert post_response.status_code == 200
    lab_id = post_response.json()["lab_id"]

    delete_response = client.delete(f"/labs/{lab_id}", headers=other_user_headers)
    assert delete_response.status_code == 404
    assert delete_response.json()["detail"] == "Lab result not found"

    response = client.get("/labs", headers=auth_headers)
    ids = [lab["lab_id"] for lab in response.json()]
    assert lab_id in ids
    
    