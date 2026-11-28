import pytest

from app import main


@pytest.fixture(autouse=True)
def isolate_demo_data(tmp_path, monkeypatch):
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
