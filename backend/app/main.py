from datetime import datetime, timedelta, timezone
from decimal import Decimal
import json
from pathlib import Path
import secrets
from typing import Annotated
from uuid import uuid4

from fastapi import Cookie, Depends, FastAPI, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(
    title="ShopSure API",
    version="0.3.0",
    openapi_tags=[
        {"name": "Login", "description": "Account registration, sign-in, session, and sign-out."},
        {"name": "Orders and Purchases", "description": "Cart, checkout, and customer order operations."},
        {"name": "Others", "description": "Product catalog and service health endpoints."},
    ],
)
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

# Credentials persist in JSON; sessions, carts, orders, and inventory remain in memory.
CREDENTIALS_PATH = Path(__file__).resolve().parent.parent / "data" / "credentials.json"

def load_credentials() -> dict[str, dict]:
    CREDENTIALS_PATH.parent.mkdir(parents=True, exist_ok=True)
    if not CREDENTIALS_PATH.exists():
        CREDENTIALS_PATH.write_text("[]\n", encoding="utf-8")
    records = json.loads(CREDENTIALS_PATH.read_text(encoding="utf-8"))
    return {str(record["id"]): record for record in records}

def save_credentials() -> None:
    CREDENTIALS_PATH.parent.mkdir(parents=True, exist_ok=True)
    CREDENTIALS_PATH.write_text(
        json.dumps(list(USERS.values()), indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

USERS: dict[str, dict] = load_credentials()
CARTS: dict[str, dict[str, int]] = {}
ORDERS: dict[str, dict] = {}
SESSIONS: dict[str, dict] = {}
PRODUCTS = [
    {"id":"p1","name":"Everyday Backpack","category":"Bags","description":"A durable carry-all for commutes and weekend plans.","price":39.99,"rating":4.7,"reviews":1248,"stock":12,"image":"https://images.unsplash.com/photo-1553062407-98eeb64c6a62?auto=format&fit=crop&w=1000&q=85"},
    {"id":"p2","name":"Insulated Water Bottle","category":"Kitchen","description":"Keep your drink cold through long days out.","price":18.50,"rating":4.5,"reviews":892,"stock":20,"image":"https://images.unsplash.com/photo-1602143407151-7111542de6e8?auto=format&fit=crop&w=1000&q=85"},
    {"id":"p3","name":"Minimal Desk Lamp","category":"Home","description":"A warm, adjustable light for focused evenings.","price":27.00,"rating":4.6,"reviews":573,"stock":8,"image":"https://images.unsplash.com/photo-1507473885765-e6ed057f782c?auto=format&fit=crop&w=1000&q=85"},
    {"id":"p4","name":"Wireless Headphones","category":"Electronics","description":"Comfortable everyday sound with a clean design.","price":64.99,"rating":4.4,"reviews":2107,"stock":14,"image":"https://images.unsplash.com/photo-1505740420928-5e560c06d30e?auto=format&fit=crop&w=1000&q=85"},
    {"id":"p5","name":"Classic Canvas Sneakers","category":"Fashion","description":"Lightweight canvas sneakers for daily wear.","price":44.00,"rating":4.3,"reviews":731,"stock":9,"image":"https://images.unsplash.com/photo-1542291026-7eec264c27ff?auto=format&fit=crop&w=1000&q=85"},
    {"id":"p6","name":"Ceramic Coffee Set","category":"Kitchen","description":"A simple two-piece set for your morning ritual.","price":32.00,"rating":4.8,"reviews":416,"stock":6,"image":"https://images.unsplash.com/photo-1514228742587-6b1558fcca3d?auto=format&fit=crop&w=1000&q=85"},
]
SESSION_COOKIE = "shopsure_session"
SESSION_DURATION = timedelta(hours=1)

class RegisterIn(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: str = Field(min_length=5, max_length=254, pattern=r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
    password: str = Field(min_length=8, max_length=128)

class LoginIn(BaseModel):
    email: str
    password: str

class CartLineIn(BaseModel):
    quantity: int = Field(ge=1, le=99)

class CheckoutIn(BaseModel):
    shipping_name: str = Field(min_length=2, max_length=100)
    address: str = Field(min_length=5, max_length=250)
    city: str = Field(min_length=2, max_length=100)
    postal_code: str = Field(min_length=3, max_length=20)
    payment_method: str = Field(pattern=r"^(card|cash_on_delivery)$")

def create_session(user_id: str, response: Response) -> None:
    session_id = secrets.token_urlsafe(32)
    SESSIONS[session_id] = {"user_id": user_id, "expires_at": datetime.now(timezone.utc) + SESSION_DURATION}
    response.set_cookie(SESSION_COOKIE, session_id, max_age=int(SESSION_DURATION.total_seconds()), httponly=True, secure=False, samesite="lax", path="/")

def get_current_user(session_id: Annotated[str | None, Cookie(alias=SESSION_COOKIE)] = None):
    session = SESSIONS.get(session_id or "")
    if session is None or session["expires_at"] <= datetime.now(timezone.utc):
        SESSIONS.pop(session_id or "", None)
        raise HTTPException(status_code=401, detail="Sign in required")
    user = USERS.get(session["user_id"])
    if user is None:
        SESSIONS.pop(session_id or "", None)
        raise HTTPException(status_code=401, detail="Account no longer exists")
    return user

def public_user(user: dict) -> dict:
    return {"id": user["id"], "name": user["name"], "email": user["email"]}

def calculate_cart(user_id: str) -> dict:
    lines = CARTS.get(user_id, {})
    items = []
    subtotal = Decimal("0.00")
    for product_id, quantity in lines.items():
        product = next(p for p in PRODUCTS if p["id"] == product_id)
        items.append({"product": product, "quantity": quantity})
        subtotal += Decimal(str(product["price"])) * quantity
    return {"items": items, "subtotal": float(subtotal), "item_count": sum(lines.values())}

@app.get("/api/health", tags=["Others"])
def health_check():
    return {"status": "ok", "service": "shopsure-api"}

@app.post("/api/auth/register", status_code=201, tags=["Login"])
def register_account(payload: RegisterIn, response: Response):
    email = payload.email.strip().lower()
    if any(user["email"] == email for user in USERS.values()):
        raise HTTPException(status_code=409, detail="An account with this email already exists")
    user = {"id": str(uuid4()), "name": payload.name.strip(), "email": email, "password": payload.password}
    USERS[user["id"]] = user
    save_credentials()
    create_session(user["id"], response)
    return {"user": public_user(user)}

@app.post("/api/auth/login", tags=["Login"])
def login_account(payload: LoginIn, response: Response):
    email = payload.email.strip().lower()
    user = next((item for item in USERS.values() if item["email"] == email), None)
    if user is None or payload.password != user["password"]:
        raise HTTPException(status_code=401, detail="Email or password is incorrect")
    create_session(user["id"], response)
    return {"user": public_user(user)}

@app.get("/api/auth/me", tags=["Login"])
def read_my_profile(user: Annotated[dict, Depends(get_current_user)]):
    return public_user(user)

@app.post("/api/auth/logout", status_code=204, tags=["Login"])
def logout_account(response: Response, session_id: Annotated[str | None, Cookie(alias=SESSION_COOKIE)] = None):
    if session_id:
        SESSIONS.pop(session_id, None)
    response.delete_cookie(SESSION_COOKIE, path="/")
    return None

@app.get("/api/products", tags=["Others"])
def browse_products(q: str | None = None, category: str | None = None):
    products = PRODUCTS
    if q:
        term = q.casefold()
        products = [p for p in products if term in p["name"].casefold() or term in p["description"].casefold()]
    if category and category.casefold() != "all":
        products = [p for p in products if p["category"].casefold() == category.casefold()]
    return products

@app.get("/api/products/{product_id}", tags=["Others"])
def read_product(product_id: str):
    product = next((p for p in PRODUCTS if p["id"] == product_id), None)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product

@app.get("/api/cart", tags=["Orders and Purchases"])
def read_cart(user: Annotated[dict, Depends(get_current_user)]):
    return calculate_cart(user["id"])

@app.put("/api/cart/items/{product_id}", tags=["Orders and Purchases"])
def update_cart_item(product_id: str, payload: CartLineIn, user: Annotated[dict, Depends(get_current_user)]):
    product = next((p for p in PRODUCTS if p["id"] == product_id), None)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    if payload.quantity > product["stock"]:
        raise HTTPException(status_code=409, detail="Requested quantity exceeds available stock")
    CARTS.setdefault(user["id"], {})[product_id] = payload.quantity
    return calculate_cart(user["id"])

@app.post("/api/cart/items/{product_id}", tags=["Orders and Purchases"])
def add_cart_item(product_id: str, payload: CartLineIn, user: Annotated[dict, Depends(get_current_user)]):
    product = next((p for p in PRODUCTS if p["id"] == product_id), None)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    cart = CARTS.setdefault(user["id"], {})
    new_quantity = cart.get(product_id, 0) + payload.quantity
    if new_quantity > product["stock"]:
        raise HTTPException(status_code=409, detail="Requested quantity exceeds available stock")
    cart[product_id] = new_quantity
    return calculate_cart(user["id"])

@app.delete("/api/cart/items/{product_id}", tags=["Orders and Purchases"])
def delete_cart_item(product_id: str, user: Annotated[dict, Depends(get_current_user)]):
    CARTS.setdefault(user["id"], {}).pop(product_id, None)
    return calculate_cart(user["id"])

@app.post("/api/checkout", status_code=201, tags=["Orders and Purchases"])
def place_demo_order(payload: CheckoutIn, user: Annotated[dict, Depends(get_current_user)]):
    cart = CARTS.get(user["id"], {})
    if not cart:
        raise HTTPException(status_code=400, detail="Your cart is empty")
    items = []
    total = Decimal("0.00")
    for product_id, quantity in cart.items():
        product = next(p for p in PRODUCTS if p["id"] == product_id)
        if quantity > product["stock"]:
            raise HTTPException(status_code=409, detail=f"Insufficient stock for {product['name']}")
        total += Decimal(str(product["price"])) * quantity
        items.append({"product_id": product_id, "name": product["name"], "quantity": quantity, "unit_price": product["price"]})
    for product_id, quantity in cart.items():
        next(p for p in PRODUCTS if p["id"] == product_id)["stock"] -= quantity
    order_id = f"SS-{uuid4().hex[:10].upper()}"
    order = {"id": order_id, "user_id": user["id"], "items": items, "total": float(total), "status": "confirmed", "payment_method": payload.payment_method, "shipping": payload.model_dump(exclude={"payment_method"}), "created_at": datetime.now(timezone.utc).isoformat()}
    ORDERS[order_id] = order
    CARTS[user["id"]] = {}
    return {key: value for key, value in order.items() if key != "user_id"}

@app.get("/api/orders", tags=["Orders and Purchases"])
def list_my_orders(user: Annotated[dict, Depends(get_current_user)]):
    return [{key: value for key, value in order.items() if key != "user_id"} for order in ORDERS.values() if order["user_id"] == user["id"]]

@app.get("/api/orders/{order_id}", tags=["Orders and Purchases"])
def read_my_order(order_id: str, user: Annotated[dict, Depends(get_current_user)]):
    order = ORDERS.get(order_id)
    if order is None or order["user_id"] != user["id"]:
        raise HTTPException(status_code=404, detail="Order not found")
    return {key: value for key, value in order.items() if key != "user_id"}
