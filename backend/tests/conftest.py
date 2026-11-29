import pytest
from fastapi.testclient import TestClient

from app import main


@pytest.fixture(autouse=True)
def isolate_demo_data(tmp_path, monkeypatch):
    # Keep registration tests from changing the real coursework credentials file.
    monkeypatch.setattr(main, "CREDENTIALS_PATH", tmp_path / "credentials.json")

    main.USERS.clear()
    main.SESSIONS.clear()
    main.CARTS.clear()
    main.ORDERS.clear()
    original_stock = {product["id"]: product["stock"] for product in main.PRODUCTS}

    yield

    main.USERS.clear()
    main.SESSIONS.clear()
    main.CARTS.clear()
    main.ORDERS.clear()
    for product in main.PRODUCTS:
        product["stock"] = original_stock[product["id"]]


@pytest.fixture
def client():
    return TestClient(main.app)
