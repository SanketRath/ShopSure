# ShopSure

ShopSure is a sample online storefront for browsing everyday products and trying a complete shopping flow. It includes a React website and a FastAPI service, with account registration and login, product search, a shopping cart, a simulated checkout, and order history.

## How it works

1. The React frontend loads the catalog and sends JSON requests to the FastAPI backend.
2. Customers can browse and search products without signing in. Registration and login create a server-side session identified by an HttpOnly cookie.
3. Signed-in customers can add products to a personal cart, change quantities, and remove items. The backend checks product IDs and available stock.
4. Checkout validates shipping details and a demo payment option, creates a confirmed sample order, reduces in-memory stock, and empties the cart. No payment is collected.
5. Customers can see their recent and past sample orders in the order pages.

Account records are stored in `backend/data/credentials.json`. **This demo stores passwords as plain text and is not suitable for real accounts or deployment.** Sessions, carts, orders, and stock are held in memory and reset when the backend restarts. There is no database or payment-provider integration.

## Technology and layout

| Location | Purpose |
|---|---|
| `frontend/` | React 18 storefront, Vite development server, routes, and page styling |
| `backend/app/` | FastAPI endpoints, account/session handling, catalog, cart, checkout, and orders |
| `backend/data/credentials.json` | Local demo account records |
| `backend/tests/` | API tests using pytest |
| `backend/automation/` | Three Selenium browser tests, test instructions, and captured screenshots |
| `backend/junit-jacoco-testing/` | Standalone Java cart business logic, JUnit 5 tests, Maven configuration, and JaCoCo report |
| `docs/manual-test-cases.md` | Manual positive and negative website cases for Login and Orders and Purchases |
| `docs/` | Architecture and workflow diagrams and testing reference material |

An [architecture diagram](docs/shopsure-architecture.svg) shows the frontend/backend interaction.

## Run locally

Prerequisites: Python, Node.js/npm, Java 17+, Apache Maven 3.8+, and Google Chrome (for Selenium).

### Start the backend

In PowerShell, from the project root:

```powershell
cd .\backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
uvicorn app.main:app --reload
```

The API is available at http://localhost:8000. Interactive API documentation is at http://localhost:8000/docs, grouped under **Login**, **Orders and Purchases**, and **Others**.

If pip reports `getaddrinfo failed` while connecting to `pypi.org`, that is a DNS or network connectivity problem, not an invalid FastAPI requirement. Check that the machine can reach the internet and that any VPN, proxy, or firewall permits access to the configured Python package index; in PowerShell, `Resolve-DnsName pypi.org` can help confirm DNS resolution. Once connectivity is restored, retry the install using the project interpreter shown above. Do not change the package requirements to work around a DNS failure.

### Start the frontend

In a second PowerShell terminal, from the project root:

```powershell
cd .\frontend
npm install
npm run dev
```

Open the Vite URL printed in the terminal (typically http://localhost:5173). The frontend uses the API at http://localhost:8000 by default; configure `VITE_API_URL` if the API is hosted elsewhere.

## Storefront pages and API

| Website route | Purpose |
|---|---|
| `/` | Browse, search, and filter the product catalog |
| `/products/{product_id}` | View product details and stock |
| `/register`, `/login` | Create an account or sign in |
| `/cart` | View and update the signed-in customer's cart |
| `/checkout` | Enter shipping details and choose a simulated payment method |
| `/order-success` | View the latest order confirmation |
| `/orders` | View order history |

The main API groups are account operations (`/api/auth/...`), catalog (`/api/products`), cart and checkout (`/api/cart`, `/api/checkout`), order history (`/api/orders`), and service health (`/api/health`).

## Testing

The prepared website manual tests focus on **Login** and **Orders and Purchases**. There are 18 cases: 9 positive and 9 negative. The cases are prepared but are **not yet recorded as executed**. Run them in the browser and enter the observed actual result and Pass/Fail status in [docs/manual-test-cases.md](docs/manual-test-cases.md); do not mark a case passed based only on its expected result.

| Testing activity | What is included | Where to run or find evidence |
|---|---|---|
| Manual testing | 18 positive and negative cases for login, registration, cart, and checkout | [Manual test cases](docs/manual-test-cases.md); execute against the running website and fill in the result columns |
| API testing | pytest coverage for backend endpoints and login behavior | `backend/tests/` |
| JUnit 5 | Six tests for cart totals, item counts, stock checks, quantity updates, removal, invalid input, and reset | [JUnit and JaCoCo module](backend/junit-jacoco-testing/); run `mvn clean test` from that directory |
| JaCoCo | Latest report: 97% instruction, 87% branch, and 97% line coverage (42/43 lines) | `backend/junit-jacoco-testing/target/site/jacoco/index.html`; regenerated by the Maven test command |
| Selenium automation | Three browser tests: valid login, invalid password, and purchase through checkout | `backend/automation/`; run `.\.venv\Scripts\python.exe -m pytest automation -v` from `backend/` while both servers are running |
| Defect reporting | One evidence-based open finding about duplicate account IDs causing one account to be overwritten during startup | [Bug report](backend/junit-jacoco-testing/BUG_REPORT.md) |

JaCoCo measures executed Java code: **instruction coverage** counts bytecode instructions, **branch coverage** measures decision outcomes, and **line coverage** counts source lines executed. The latest run covered 42 of 43 lines, 14 of 16 branches, and 200 of 205 instructions. The uncovered line is the stock-rejection path in `CartCalculator.updateItem`; the tests exercise over-stock rejection when adding an item, but not when updating one. These figures describe the Java cart calculator only, not the Python API or React frontend.

The Selenium suite saves browser evidence under `backend/automation/artifacts/`:

- [Valid login screenshot](backend/automation/artifacts/test_valid_login_shows_signed_in_user.png)
- [Invalid password screenshot](backend/automation/artifacts/test_invalid_password_shows_error.png)
- [Purchase and checkout screenshot](backend/automation/artifacts/test_purchase_item_and_complete_checkout.png)

For browser automation, keep the backend and frontend running, install backend requirements if necessary (`.\.venv\Scripts\python.exe -m pip install -r requirements.txt` from `backend/`), then run `.\.venv\Scripts\python.exe -m pytest automation -v` from `backend/`. Restart the backend before a fresh purchase run to restore in-memory stock and orders.

