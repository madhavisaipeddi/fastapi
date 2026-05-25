from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_root():
    response = client.get("/")
    assert response.status_code == 200

def test_create_item():
    response = client.post(
        "/items",
        json={
            "name": "Phone",
            "description": "Smart Phone",
            "price": 1000
        }
    )

    assert response.status_code == 201
    data = response.json()

    assert data["name"] == "Phone"