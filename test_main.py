"""Unit tests for the Employee Management API."""

import pytest
from fastapi.testclient import TestClient

from main import app, employees_db

client = TestClient(app)

VALID_EMPLOYEE = {
    "name": "Ada Lovelace",
    "email": "ada@example.com",
    "department": "Engineering",
    "age": 30,
    "salary": 75000.0,
}


@pytest.fixture(autouse=True)
def reset_db():
    employees_db.clear()
    yield
    employees_db.clear()


def _create_employee(**overrides) -> dict:
    payload = {**VALID_EMPLOYEE, **overrides}
    response = client.post("/employees/", json=payload)
    assert response.status_code == 201
    return response.json()


def test_create_employee():
    response = client.post("/employees/", json=VALID_EMPLOYEE)
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["name"] == "Ada Lovelace"
    assert data["email"] == "ada@example.com"


def test_create_employee_invalid_data():
    response = client.post(
        "/employees/",
        json={**VALID_EMPLOYEE, "email": "not-an-email", "age": 10},
    )
    assert response.status_code == 422


def test_create_employee_duplicate_email():
    _create_employee()
    response = client.post("/employees/", json=VALID_EMPLOYEE)
    assert response.status_code == 409


def test_list_employees():
    _create_employee()
    _create_employee(email="grace@example.com", name="Grace Hopper")
    response = client.get("/employees/")
    assert response.status_code == 200
    assert len(response.json()) == 2


def test_list_employees_empty():
    response = client.get("/employees/")
    assert response.status_code == 200
    assert response.json() == []


def test_get_employee():
    created = _create_employee()
    response = client.get(f"/employees/{created['id']}")
    assert response.status_code == 200
    assert response.json() == created


def test_get_employee_not_found():
    response = client.get("/employees/999")
    assert response.status_code == 404


def test_update_employee():
    created = _create_employee()
    response = client.put(
        f"/employees/{created['id']}",
        json={**VALID_EMPLOYEE, "name": "Ada Byron", "salary": 90000.0},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Ada Byron"
    assert data["salary"] == 90000.0
    assert data["id"] == created["id"]


def test_update_employee_not_found():
    response = client.put("/employees/999", json=VALID_EMPLOYEE)
    assert response.status_code == 404


def test_update_employee_duplicate_email():
    _create_employee()
    other = _create_employee(email="grace@example.com", name="Grace Hopper")
    response = client.put(f"/employees/{other['id']}", json=VALID_EMPLOYEE)
    assert response.status_code == 409


def test_delete_employee():
    created = _create_employee()
    response = client.delete(f"/employees/{created['id']}")
    assert response.status_code == 204
    assert client.get(f"/employees/{created['id']}").status_code == 404


def test_delete_employee_not_found():
    response = client.delete("/employees/999")
    assert response.status_code == 404


def test_api_documentation_available():
    assert client.get("/docs").status_code == 200
    openapi = client.get("/openapi.json")
    assert openapi.status_code == 200
    assert openapi.json()["info"]["title"] == "Employee Management API"
