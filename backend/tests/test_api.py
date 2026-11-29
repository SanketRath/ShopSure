from app import main


def create_account(client):
    response = client.post("/api/auth/register", json={
        "name": "Taylor Reed",
        "email": "taylor@example.com",
        "password": "correct-horse-7",
    })
    assert response.status_code == 201
    return response.json()["user"]


def test_health_and_product_routes(client):
    health = client.get("/api/health")
    assert health.status_code == 200
    assert health.json() == {"status": "ok", "service": "shopsure-api"}

    products = client.get("/api/products")
    assert products.status_code == 200
    assert len(products.json()) == len(main.PRODUCTS)
    assert len(products.json()) == 16

    search = client.get("/api/products", params={"q": "backpack"})
    assert [product["id"] for product in search.json()] == ["p1"]
    kitchen = client.get("/api/products", params={"category": "Kitchen"})
    assert {product["id"] for product in kitchen.json()} == {"p2", "p6", "p13"}

    assert client.get("/api/products/p1").json()["name"] == "Everyday Backpack"
    assert client.get("/api/products/missing").status_code == 404


def test_logout_clears_session_and_protected_profile(client):
    create_account(client)
    session_id = client.cookies.get(main.SESSION_COOKIE)
    assert client.get("/api/auth/me").status_code == 200

    response = client.post("/api/auth/logout")
    assert response.status_code == 204
    assert session_id not in main.SESSIONS
    assert client.get("/api/auth/me").status_code == 401


def test_cart_requires_login(client):
    assert client.get("/api/cart").status_code == 401
    assert client.post("/api/cart/items/p1", json={"quantity": 1}).status_code == 401


def test_cart_item_operations_and_stock_validation(client):
    create_account(client)

    added = client.post("/api/cart/items/p1", json={"quantity": 2})
    assert added.status_code == 200
    assert added.json()["item_count"] == 2
    assert added.json()["subtotal"] == 79.98

    updated = client.put("/api/cart/items/p1", json={"quantity": 3})
    assert updated.status_code == 200
    assert updated.json()["item_count"] == 3
    assert updated.json()["subtotal"] == 119.97

    assert client.put("/api/cart/items/p1", json={"quantity": 99}).status_code == 409
    assert client.post("/api/cart/items/missing", json={"quantity": 1}).status_code == 404

    removed = client.delete("/api/cart/items/p1")
    assert removed.status_code == 200
    assert removed.json()["item_count"] == 0
    assert removed.json()["subtotal"] == 0


def test_checkout_rejects_empty_cart(client):
    create_account(client)
    response = client.post("/api/checkout", json={
        "shipping_name": "Taylor Reed",
        "address": "12 Sample Street",
        "city": "Pune",
        "postal_code": "411001",
        "payment_method": "card",
    })

    assert response.status_code == 400
    assert response.json()["detail"] == "Your cart is empty"
    assert client.get("/api/orders").json() == []


def test_checkout_updates_stock_clears_cart_and_creates_order_history(client):
    create_account(client)
    assert client.post("/api/cart/items/p1", json={"quantity": 2}).status_code == 200

    order_response = client.post("/api/checkout", json={
        "shipping_name": "Taylor Reed",
        "address": "12 Sample Street",
        "city": "Pune",
        "postal_code": "411001",
        "payment_method": "card",
    })

    assert order_response.status_code == 201
    order = order_response.json()
    assert order["status"] == "confirmed"
    assert order["total"] == 79.98
    assert order["items"][0]["quantity"] == 2
    assert client.get("/api/cart").json()["item_count"] == 0
    assert main.PRODUCTS[0]["stock"] == 10

    orders = client.get("/api/orders")
    assert orders.status_code == 200
    assert [item["id"] for item in orders.json()] == [order["id"]]
    assert client.get(f"/api/orders/{order['id']}").json()["id"] == order["id"]
    assert client.get("/api/orders/missing").status_code == 404
