from fastapi.testclient import TestClient
from main import app
import lab_explainer
from lab_explainer import classify, ExplanationUnavailable

client = TestClient(app)

LOW_VITAMIN_D = {
    "test_name": "Vitamin D",
    "value": 22.5,
    "test_date": "2026-12-01",
    "reference_low": 30.0,
    "reference_high": 100.0,
    "doctor_notes": "Patient John Smith, call back Monday",
}


def add_lab(headers, lab=LOW_VITAMIN_D):
    response = client.post("/labs", json=lab, headers=headers)
    return response.json()["lab_id"]


def test_classify():
    assert classify(22.5, 30.0, 100.0) == "low"
    assert classify(50.0, 30.0, 100.0) == "normal"
    assert classify(150.0, 30.0, 100.0) == "high"
    assert classify(30.0, 30.0, 100.0) == "normal"  


def test_explain_uses_ai_and_code_decides_status(auth_headers, monkeypatch):
    # Arrange
    monkeypatch.setattr(lab_explainer, "call_llm", lambda prompt: "FAKE EXPLANATION")
    lab_id = add_lab(auth_headers)

    # Act
    response = client.post(f"/labs/{lab_id}/explain", headers=auth_headers)

    # Assert
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "low"            
    assert body["ai_generated"] is True
    assert body["explanation"] == "FAKE EXPLANATION"
    assert "not medical advice" in body["disclaimer"]

def test_explain_when_ai_is_down(auth_headers, monkeypatch):
    def broken_ai(prompt):
        raise ExplanationUnavailable("503 high demand")

    monkeypatch.setattr(lab_explainer, "call_llm", broken_ai)
    lab_id = add_lab(auth_headers)

    response = client.post(f"/labs/{lab_id}/explain", headers=auth_headers)

    assert response.status_code == 200
    body = response.json()
    assert body["ai_generated"] is False
    assert "busy" in body["explanation"]
    assert body["status"] == "low"


def test_prompt_does_not_include_doctor_notes(auth_headers, monkeypatch):
    captured = {}

    def spy_ai(prompt):
        captured["prompt"] = prompt
        return "ok"

    monkeypatch.setattr(lab_explainer, "call_llm", spy_ai)
    lab_id = add_lab(auth_headers)

    client.post(f"/labs/{lab_id}/explain", headers=auth_headers)

    assert "John Smith" not in captured["prompt"]
    assert "22.5" in captured["prompt"]


def test_explain_unknown_test_does_not_call_ai(auth_headers, monkeypatch):
    def must_not_be_called(prompt):
        raise AssertionError("AI should not be called for unknown tests")

    monkeypatch.setattr(lab_explainer, "call_llm", must_not_be_called)
    lab_id = add_lab(auth_headers, {**LOW_VITAMIN_D, "test_name": "Banana Level"})

    response = client.post(f"/labs/{lab_id}/explain", headers=auth_headers)

    assert response.status_code == 200
    body = response.json()
    assert body["ai_generated"] is False
    assert "won't guess" in body["explanation"]


def test_cannot_explain_other_users_lab(auth_headers, other_user_headers):
    lab_id = add_lab(auth_headers)

    response = client.post(f"/labs/{lab_id}/explain", headers=other_user_headers)

    assert response.status_code == 404
    assert response.json()["detail"] == "Lab result not found"

