"""API integration tests using isolated SQLite databases."""

import pytest
from sqlalchemy import create_engine
from webtest import TestApp

from products_api import main
from products_api.models import Base


@pytest.fixture()
def app(tmp_path):
    """Create a fresh schema and WSGI app for each test."""
    database_file = tmp_path / "test.sqlite"
    engine = create_engine(f"sqlite:///{database_file}")
    Base.metadata.create_all(engine)
    application = TestApp(main({}, dbengine=engine))
    yield application
    application.app.registry["dbengine"].dispose()


def create_category(app, name="Peralatan", description="Kebutuhan sehari-hari"):
    """Create category required by product endpoint."""
    return app.post_json(
        "/api/v1/categories",
        {"name": name, "description": description},
        status=201,
    ).json


def test_category_create_and_list(app):
    """Category can be created and listed as JSON."""
    created = create_category(app)
    assert created["name"] == "Peralatan"

    response = app.get("/api/v1/categories")
    assert response.status_code == 200
    assert response.json[0]["id"] == created["id"]


def test_category_required_name_validation(app):
    """Missing category name returns a Marshmallow error response."""
    response = app.post_json("/api/v1/categories", {}, status=400)
    assert "name" in response.json["errors"]


def test_product_crud_and_category_relation(app):
    """Product CRUD includes its related category in serialized output."""
    category = create_category(app)
    payload = {
        "name": "Mouse Wireless",
        "description": "Mouse untuk kuliah",
        "price": 125000,
        "sku": "MOU-001",
        "category_id": category["id"],
    }
    created = app.post_json("/api/v1/products", payload, status=201).json
    assert created["category"]["name"] == "Peralatan"

    detail = app.get(f"/api/v1/products/{created['id']}")
    assert detail.status_code == 200
    assert detail.json["sku"] == "MOU-001"

    updated = app.put_json(
        f"/api/v1/products/{created['id']}",
        {"price": 119000},
    )
    assert updated.json["price"] == 119000

    deleted = app.delete(f"/api/v1/products/{created['id']}")
    assert deleted.status_code == 200
    assert deleted.json["success"] is True
    assert app.get("/api/v1/products").json == []


def test_product_validation_and_missing_category(app):
    """Invalid price and unknown category are rejected before insertion."""
    response = app.post_json(
        "/api/v1/products",
        {
            "name": "Mouse",
            "price": 0,
            "sku": "MOU-002",
            "category_id": 1,
        },
        status=400,
    )
    assert "price" in response.json["errors"]

    category = create_category(app)
    response = app.post_json(
        "/api/v1/products",
        {
            "name": "Mouse",
            "price": 100,
            "sku": "MOU-003",
            "category_id": category["id"] + 20,
        },
        status=400,
    )
    assert "category_id" in response.json["errors"]


def test_missing_product_returns_404(app):
    """Unknown product ID returns HTTP 404."""
    response = app.get("/api/v1/products/999", status=404)
    assert response.json["error"] == "Produk tidak ditemukan"


def test_category_cannot_be_deleted_while_products_exist(app):
    """A category with products cannot be removed."""
    category = create_category(app)
    app.post_json(
        "/api/v1/products",
        {
            "name": "Mouse",
            "price": 100,
            "sku": "MOU-004",
            "category_id": category["id"],
        },
        status=201,
    )
    response = app.delete(f"/api/v1/categories/{category['id']}", status=400)
    assert "category" in response.json["errors"]
