import pytest

from app import app, submissions

VALID = {"name": "Ali Khan", "regNo": "FA23-BSE-001", "title": "DevOps Assignment",
         "submissionUrl": "https://github.com/ali/devops"}


@pytest.fixture
def client():
    submissions.clear()
    return app.test_client()


def test_valid_submission_is_saved(client):
    assert client.post("/api/submissions", json=VALID).status_code == 201
    assert len(client.get("/api/submissions").get_json()["data"]) == 1


def test_missing_registration_number_is_rejected(client):
    data = {k: v for k, v in VALID.items() if k != "regNo"}
    assert client.post("/api/submissions", json=data).status_code == 400
    assert submissions == []


def test_invalid_url_is_rejected_and_not_saved(client):
    data = {**VALID, "submissionUrl": "invalid-url-string"}
    assert client.post("/api/submissions", json=data).status_code == 400
    assert submissions == []
