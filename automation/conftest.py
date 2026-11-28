import json
import os
from pathlib import Path

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait


PROJECT_ROOT = Path(__file__).resolve().parents[1]
ARTIFACTS_DIR = Path(os.getenv("SHOP_SURE_ARTIFACTS", PROJECT_ROOT / "automation" / "artifacts"))


@pytest.fixture(scope="session")
def base_url():
    return os.getenv("SHOP_SURE_BASE_URL", "http://localhost:5173").rstrip("/")


@pytest.fixture(scope="session")
def test_account():
    credentials_path = Path(os.getenv(
        "SHOP_SURE_CREDENTIALS_FILE",
        PROJECT_ROOT / "backend" / "data" / "credentials.json",
    ))
    records = json.loads(credentials_path.read_text(encoding="utf-8"))
    if not records:
        pytest.fail(f"No test accounts found in {credentials_path}")

    # The current project data has duplicate IDs for some accounts. Use the first
    # record, whose ID is unique, rather than an account that gets overwritten.
    account = records[0]
    return {"name": account["name"], "email": account["email"], "password": account["password"]}


@pytest.fixture
def driver(request):
    options = Options()
    if os.getenv("SHOP_SURE_HEADLESS", "1") == "1":
        options.add_argument("--headless=new")
    options.add_argument("--window-size=1440,1000")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    browser = webdriver.Chrome(options=options)
    browser.implicitly_wait(0)
    yield browser

    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    safe_name = request.node.name.replace("/", "_").replace("\\", "_")
    browser.save_screenshot(str(ARTIFACTS_DIR / f"{safe_name}.png"))
    browser.quit()


@pytest.fixture
def wait(driver):
    return WebDriverWait(driver, 12)
