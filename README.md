# ShopSure

A multi-page shopping demo for a software testing project. It has a React storefront, a FastAPI API, session-cookie login, plaintext JSON credential storage, product browsing, cart management, simulated checkout, and order history.

## Current phase

Login credentials (ID/email, name, and password) are stored as plain text in `backend/data/credentials.json`, as requested for this coursework demo. Sessions, carts, orders, and product stock remain in memory and reset when the API process restarts. The project has no database connection. Login uses a random, server-side session ID in an HttpOnly cookie; sessions expire after one hour.

The checkout is a sample transaction only. It does not connect to a payment provider or accept card numbers.

## Run locally

### Backend (PowerShell)

```powershell
cd .\backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Interactive API docs: http://localhost:8000/docs

The Swagger UI groups routes under **Login**, **Orders and Purchases**, and **Others**.

### Frontend (second terminal)

```powershell
cd .\frontend
npm install
npm run dev
```

Open the local Vite URL printed in the terminal. The API defaults to http://localhost:8000; set `VITE_API_URL` in the frontend environment if needed.

## Pages

- `/` Home, search, category filtering, product cards
- `/products/{product_id}` Product detail page
- `/register` Registration
- `/login` Login
- `/cart` Authenticated cart with quantity controls
- `/checkout` Shipping details and simulated payment choice
- `/order-success` Confirmation
- `/orders` Order history

## API routes

- `POST /api/auth/register`, `POST /api/auth/login`, `GET /api/auth/me`, `POST /api/auth/logout`
- `GET /api/products`, `GET /api/products/{product_id}`
- `GET /api/cart`, `POST /api/cart/items/{product_id}`, `PUT /api/cart/items/{product_id}`, `DELETE /api/cart/items/{product_id}`
- `POST /api/checkout`, `GET /api/orders`, `GET /api/orders/{order_id}`
- `GET /api/health`

The project’s two selected testing modules are **Login** and **Orders and Purchases**. Website manual cases are listed in `docs/manual-test-cases.md`. API tests live in `backend/tests` and use pytest. Selenium browser tests and setup instructions are in `backend/automation/`.

