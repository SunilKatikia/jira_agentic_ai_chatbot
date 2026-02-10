from app import app


def test_index_loads():
    client = app.test_client()
    response = client.get("/")
    assert response.status_code == 200
    assert b"Agentic AI Jira Chatbot" in response.data


def test_health_endpoint():
    client = app.test_client()
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "ok"


def test_chat_requires_message():
    client = app.test_client()
    response = client.post("/chat", json={})
    assert response.status_code == 400


def test_chat_rejects_oversized_payload():
    client = app.test_client()
    long_message = "x" * 5001
    response = client.post("/chat", json={"message": long_message})
    assert response.status_code == 502
    assert "Message too long" in response.get_json()["error"]
