from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_create_expense_and_get_expenses():
    payload = {
        "name": "Groceries",
        "amount": 120.5,
        "category": "Food",
    }

    create_response = client.post("/expenses/", json=payload)
    assert create_response.status_code == 200, create_response.text
    data = create_response.json()
    assert data["name"] == "Groceries"
    assert data["amount"] == 120.5
    assert data["category"] == "Food"
    assert "expense_id" in data

    list_response = client.get("/expenses/")
    assert list_response.status_code == 200, list_response.text
    assert len(list_response.json()) >= 1


def test_filter_expenses_by_month():
    response = client.get("/expenses/month/2026/8/")
    assert response.status_code == 200, response.text
    assert isinstance(response.json(), list)


def test_totals_endpoint():
    response = client.get("/totals/")
    assert response.status_code == 200, response.text
    payload = response.json()
    assert "total_expense" in payload
    assert "total_salary" in payload
    assert "remaining_amount" in payload
