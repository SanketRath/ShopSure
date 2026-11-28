from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC


def sign_in(driver, wait, base_url, account, password=None):
    driver.get(f"{base_url}/login")
    wait.until(EC.visibility_of_element_located((By.NAME, "email"))).send_keys(account["email"])
    driver.find_element(By.NAME, "password").send_keys(password or account["password"])
    driver.find_element(By.CSS_SELECTOR, ".auth-card button[type='submit'], .auth-card button").click()


def test_valid_login_shows_signed_in_user(driver, wait, base_url, test_account):
    sign_in(driver, wait, base_url, test_account)

    greeting = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".header-account")))
    assert f"Hello, {test_account['name'].split()[0]}" in greeting.text
    assert driver.current_url.rstrip("/") == base_url


def test_invalid_password_shows_error(driver, wait, base_url, test_account):
    sign_in(driver, wait, base_url, test_account, password="DefinitelyWrong123")

    error = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".auth-card .error-banner")))
    assert "incorrect" in error.text.lower()
    assert "/login" in driver.current_url


def test_purchase_item_and_complete_checkout(driver, wait, base_url, test_account):
    sign_in(driver, wait, base_url, test_account)
    wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".header-account")))

    add_to_cart = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, ".product-card .add-button")))
    add_to_cart.click()
    wait.until(EC.text_to_be_present_in_element((By.CSS_SELECTOR, ".product-card .inline-notice"), "Added to cart"))

    driver.find_element(By.CSS_SELECTOR, ".cart-link").click()
    wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".cart-item")))
    driver.find_element(By.CSS_SELECTOR, ".subtotal-card .buy-button").click()

    wait.until(EC.visibility_of_element_located((By.ID, "checkout-form")))
    driver.find_element(By.NAME, "shipping_name").send_keys(test_account["name"])
    driver.find_element(By.NAME, "address").send_keys("12 Selenium Test Street")
    driver.find_element(By.NAME, "city").send_keys("Pune")
    driver.find_element(By.NAME, "postal_code").send_keys("411001")
    driver.find_element(By.CSS_SELECTOR, "button[form='checkout-form']").click()

    confirmation = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".success-page h1")))
    assert "Thanks," in confirmation.text
    assert "ORDER CONFIRMED" in driver.find_element(By.CSS_SELECTOR, ".success-page .eyebrow").text
    assert driver.find_element(By.CSS_SELECTOR, ".success-order").is_displayed()
