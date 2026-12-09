import importlib
import pytest


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv(
        "DATABASE_PATH", str(tmp_path / "test.db")
    )

    import app
    importlib.reload(app)

    app.app.config["TESTING"] = True

    return app.app.test_client()


def test_homepage(client):
    response = client.get("/")
    assert response.status_code == 200


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json["status"] == "healthy"


def test_version(client):
    response = client.get("/version")
    assert response.status_code == 200
    assert response.json["application"] == "IT Support Ticket System"
    assert "version" in response.json


def test_create_ticket(client):
    response = client.post("/tickets", data={
        "title": "Network Issue",
        "description": "Internet is not working",
        "priority": "High"
    })

    assert response.status_code == 302

    response = client.get("/")
    assert b"Network Issue" in response.data


def test_invalid_ticket(client):
    response = client.post("/tickets", data={
        "title": "",
        "description": "Internet issue",
        "priority": "High"
    })

    assert response.status_code == 400


def test_update_ticket(client):
    client.post("/tickets", data={
        "title": "Network Issue",
        "description": "Internet issue",
        "priority": "High"
    })

    response = client.post("/tickets/1/status", data={
        "status": "Resolved"
    })

    assert response.status_code == 302

    import app

    with app.connect() as db:
        ticket = db.execute(
            "SELECT status FROM tickets WHERE id = 1"
        ).fetchone()

    assert ticket["status"] == "Resolved"


def test_delete_ticket(client):
    client.post("/tickets", data={
        "title": "Network Issue",
        "description": "Internet issue",
        "priority": "High"
    })

    response = client.post("/tickets/1/delete")

    assert response.status_code == 302

    response = client.get("/")
    assert b"Network Issue" not in response.data