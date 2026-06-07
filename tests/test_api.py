"""Tests E2E con el TestClient de FastAPI (basado en httpx).

Concepto clave: TestClient ejecuta la app en memoria. No hace falta
levantar uvicorn. Cada test parte de la `app` importada; usamos `reset()`
para que el estado sea independiente entre tests.
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app import database
from app.main import app

client = TestClient(app)
API_KEY = "test-key"


@pytest.fixture(autouse=True)
def _clean_state():
    database.reset()
    database.seed()
    yield
    database.reset()


def test_root_serves_metadata():
    r = client.get("/")
    assert r.status_code == 200
    body = r.json()
    assert body["name"] == "FastAPI Demo API"
    assert body["docs"] == "/docs"
    assert body["openapi"] == "/openapi.json"


def test_openapi_is_generated():
    r = client.get("/openapi.json")
    assert r.status_code == 200
    spec = r.json()
    assert "/items/" in spec["paths"]
    assert spec["info"]["title"] == "FastAPI Demo API"


def test_list_items_returns_seeded_data():
    r = client.get("/items")
    assert r.status_code == 200
    body = r.json()
    assert len(body) == 2
    assert {it["name"] for it in body} == {"Camiseta", "Taza"}


def test_list_items_pagination():
    r = client.get("/items?skip=1&limit=1")
    assert r.status_code == 200
    body = r.json()
    assert len(body) == 1
    assert body[0]["name"] == "Taza"


def test_get_item_ok():
    r = client.get("/items/1")
    assert r.status_code == 200
    assert r.json()["name"] == "Camiseta"


def test_get_item_not_found():
    r = client.get("/items/999")
    assert r.status_code == 404
    assert "999" in r.json()["detail"]


def test_get_item_invalid_id_returns_422():
    # Path(ge=1) -> 422 antes de llegar al handler.
    r = client.get("/items/0")
    assert r.status_code == 422


def test_create_item_requires_api_key():
    r = client.post("/items", json={"name": "Libro", "price": 12.5})
    assert r.status_code == 401
    assert "API-Key" in r.json()["detail"]


def test_create_item_ok():
    r = client.post(
        "/items",
        json={"name": "Libro", "price": 12.5},
        headers={"X-API-Key": API_KEY},
    )
    assert r.status_code == 201
    body = r.json()
    assert body["id"] == 3
    assert body["name"] == "Libro"
    assert body["price"] == 12.5


def test_create_item_validates_body():
    # price <= 0 viola la restricción del schema.
    r = client.post(
        "/items",
        json={"name": "X", "price": -1},
        headers={"X-API-Key": API_KEY},
    )
    assert r.status_code == 422
    errors = r.json()["detail"]
    assert any("price" in e["loc"] for e in errors)


def test_create_item_rejects_missing_fields():
    r = client.post(
        "/items",
        json={"name": "X"},  # falta price
        headers={"X-API-Key": API_KEY},
    )
    assert r.status_code == 422


def test_update_item_partial():
    r = client.patch(
        "/items/1",
        json={"price": 24.99},
        headers={"X-API-Key": API_KEY},
    )
    assert r.status_code == 200
    body = r.json()
    assert body["name"] == "Camiseta"  # intacto
    assert body["price"] == 24.99


def test_update_item_not_found():
    r = client.patch(
        "/items/999",
        json={"name": "Nada"},
        headers={"X-API-Key": API_KEY},
    )
    assert r.status_code == 404


def test_delete_item_ok():
    r = client.delete("/items/1", headers={"X-API-Key": API_KEY})
    assert r.status_code == 204
    assert r.content == b""

    # y ya no existe
    r2 = client.get("/items/1")
    assert r2.status_code == 404


def test_delete_item_not_found():
    r = client.delete("/items/999", headers={"X-API-Key": API_KEY})
    assert r.status_code == 404


def test_swagger_docs_are_exposed():
    r = client.get("/docs")
    assert r.status_code == 200
    assert "swagger" in r.text.lower()
