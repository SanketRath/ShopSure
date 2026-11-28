# ShopSure Selenium UI Automation

This suite automates three browser-level checks for the Login and Orders/Purchases modules:

1. Valid login greets the current test account.
2. Invalid password displays the sign-in error and does not log the user in.
3. A signed-in user adds a product to the cart and completes the sample checkout.

The account is read from `backend/data/credentials.json` at runtime. The tests use the first record, so they do not embed a password in the test code. The current JSON has duplicate IDs on later rows; those rows are not selected because duplicate IDs cause the API's account loader to overwrite an earlier row.

## Setup and run (PowerShell)

Open three terminals from the ShopSure project folder:

```powershell
# Terminal 1: API
cd backend
venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

If the virtual environment is not available, create one and install `backend\requirements.txt` first. From the project root, the API command can also be run as:

```powershell
backend\venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

```powershell
# Terminal 2: frontend (from project root)
cd frontend
npm run dev
```

```powershell
# Terminal 3: Selenium tests (from project root)
python -m pip install -r automation\requirements.txt
python -m pytest automation -v
```

Selenium 4 uses Selenium Manager to locate or obtain a compatible ChromeDriver. Google Chrome must be installed. Set `SHOP_SURE_HEADLESS=0` to watch the browser, or `SHOP_SURE_BASE_URL`, `SHOP_SURE_CREDENTIALS_FILE`, and `SHOP_SURE_ARTIFACTS` to override the defaults. Test screenshots are saved under `automation\artifacts\`.

The checkout test creates a sample order and reduces in-memory product stock. Restart the API before rerunning the suite to reset stock and in-memory orders.
