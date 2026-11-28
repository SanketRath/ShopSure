# ShopSure Manual Test Cases

## Scope and execution notes

The selected modules are **Login** and **Orders and Purchases**. These are manual website tests: perform each step in the ShopSure frontend, observe the page, then fill in the Actual result and mark Pass or Fail. The earlier results came from Swagger/API requests and are not counted as website manual execution.

Start the FastAPI server and React frontend before testing. Use the account details in `backend/data/credentials.json` for existing-account tests. Do not copy passwords into this report. The JSON currently contains three records, but the Ayush-Test and Aarya-Test records share the same ID. Since the API loads users keyed by ID, only the later record with that duplicated ID will be available after startup; use the Sanket-Test account unless the IDs are corrected.

**Environment:** ShopSure website in a desktop browser; FastAPI backend; credentials stored in JSON; cart, orders, sessions, and inventory held in memory.

**Execution state:** These website cases are prepared but not yet executed. Record results during your own manual run. Do not copy expected results into Actual result.

### Accounts currently listed in the credential file

| Name | Login email | Note |
|---|---|---|
| Sanket-Test | `sanket@gmail.com` | First record and currently usable for login testing. |
| Ayush-Test | `ayush@gmail.com` | Shares its ID with Aarya-Test, so it is overwritten when the API loads the file. |
| Aarya-Test | `aarya@gmail.com` | Shares its ID with Ayush-Test; this later record replaces Ayush-Test in the in-memory account map. |

Read passwords from the local JSON file when you perform the cases; this report intentionally does not repeat them.

## Login module

| ID | Type | Test case and website steps | Test data | Expected result | Actual result | Status |
|---|---|---|---|---|---|---|
| L-01 | Positive | Open **Sign in**, enter an existing account's credentials, and submit. | Use an available account from the JSON file. | Home page opens and header greets the signed-in user. | To be recorded | Not executed |
| L-02 | Negative | Attempt to sign in to an existing account with an incorrect password. | Existing email; deliberately incorrect password. | Sign-in is rejected and an error message appears. | To be recorded | Not executed |
| L-03 | Negative | Attempt to sign in using an email not in the credential file. | `unknown.user@example.com`; any password. | Sign-in is rejected and an error message appears. | To be recorded | Not executed |
| L-04 | Positive | Open **Create your account**, enter a new name, email, and password, and submit. | Use a unique email and password of at least 8 characters. | Account is created, user is signed in, and the new credential record is saved in the JSON file. | To be recorded | Not executed |
| L-05 | Negative | Try to register another account using an email that already exists. | An existing account email. | Registration is rejected with a duplicate-account message. | To be recorded | Not executed |
| L-06 | Negative | Enter an invalid email address in the registration form and submit. | `not-an-email`. | Browser validation prevents submission or the page reports invalid email. | To be recorded | Not executed |
| L-07 | Negative | Enter a password shorter than 8 characters in the registration form. | `short7`. | Browser validation prevents submission; no account is created. | To be recorded | Not executed |
| L-08 | Positive | While signed in, click **Sign out** in the header. | Any signed-in account. | Header returns to the signed-out state; protected pages require sign-in. | To be recorded | Not executed |

## Orders and Purchases module

| ID | Type | Test case and website steps | Test data | Expected result | Actual result | Status |
|---|---|---|---|---|---|---|
| P-01 | Positive | Sign in, open the home page, and click **Add to Cart** on an in-stock product. | Everyday Backpack (`p1`). | Success notice appears and cart count increases. | To be recorded | Not executed |
| P-02 | Positive | Open the cart and increase the quantity of an item. | Set quantity from 1 to 2. | Quantity and subtotal update to reflect two units. | To be recorded | Not executed |
| P-03 | Positive | Reduce an item quantity, then delete the item from the cart. | Any cart item. | Quantity updates; after deletion, the empty-cart message appears and subtotal becomes zero. | To be recorded | Not executed |
| P-04 | Negative | Open a product URL with an unknown product ID. | `/products/missing`. | Product-not-found message or not-found page appears; no item can be added. | To be recorded | Not executed |
| P-05 | Negative | Sign out, then open the cart page. | `/cart`. | App redirects to the sign-in page; cart contents are not shown. | To be recorded | Not executed |
| P-06 | Negative | Sign in with an empty cart, open `/checkout`, and try to proceed. | No cart items. | Empty-cart message appears; no order is placed. | To be recorded | Not executed |
| P-07 | Positive | Add an in-stock item, proceed to checkout, enter valid shipping information, keep card selected, and place the order. | Valid name/address/city/postal code; card. | Order confirmation page shows an order number and total; cart is cleared. | To be recorded | Not executed |
| P-08 | Positive | Add an in-stock item and complete checkout with cash on delivery selected. | Valid shipping details; cash on delivery. | Order confirmation page shows the completed sample transaction. | To be recorded | Not executed |
| P-09 | Negative | Add an item, open checkout, leave a required shipping field blank, and submit. | Missing street address or city. | Browser required-field validation blocks submission; no order is placed. | To be recorded | Not executed |
| P-10 | Positive | After a successful purchase, open **Returns & Orders**. | An order placed in P-07 or P-08. | The new order appears in the order list with its status and total. | To be recorded | Not executed |

## Result summary

| Total | Passed | Failed | Not executed |
|---:|---:|---:|---:|
| 18 | 0 | 0 | 18 |

After performing the cases on the website, replace each placeholder with the observed behavior, update each status, and recalculate the summary. Record only reproducible defects; do not invent defects.
