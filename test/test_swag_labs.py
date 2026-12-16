import re
from playwright.sync_api import Page, expect
from pages.login_page import LoginPage
from pages.inventory_page import InventoryPage
from pages.checkout_page import CheckoutPage


# TC-01: Valid login with standard_user credentials (Happy Path)
def test_tc01_valid_login(page: Page):
    login_page = LoginPage(page)
    inventory_page = InventoryPage(page)

    login_page.goto()
    login_page.login("standard_user", "secret_sauce")

    expect(page).to_have_url(re.compile(r".*/inventory\.html"))
    expect(page).to_have_title("Swag Labs")
    expect(inventory_page.inventory_items).to_have_count(6)


# TC-02: Add single product to shopping cart (Happy Path)
def test_tc02_add_single_product_to_cart(page: Page):
    login_page = LoginPage(page)
    inventory_page = InventoryPage(page)

    login_page.goto()
    login_page.login("standard_user", "secret_sauce")
    inventory_page.add_backpack_to_cart()

    expect(inventory_page.remove_backpack_button()).to_be_visible()
    expect(inventory_page.cart_badge).to_have_text("1")


# TC-03: Complete end-to-end checkout flow (Happy Path)
def test_tc03_complete_checkout_flow(page: Page):
    login_page = LoginPage(page)
    inventory_page = InventoryPage(page)
    checkout_page = CheckoutPage(page)

    login_page.goto()
    login_page.login("standard_user", "secret_sauce")
    inventory_page.add_backpack_to_cart()
    inventory_page.open_cart()

    checkout_page.start_checkout()
    checkout_page.fill_shipping_info("Jane", "Doe", "10001")

    expect(page).to_have_url(re.compile(r".*/checkout-step-two\.html"))
    expect(checkout_page.total_label).to_have_text("Total: $99.99")

    checkout_page.finish_order()

    expect(page).to_have_url(re.compile(r".*/checkout-complete\.html"))
    expect(checkout_page.complete_header).to_be_visible()
    expect(inventory_page.cart_badge).to_be_hidden()


# TC-04: Sort products by Price (low to high) (Happy Path)
def test_tc04_sort_products_low_to_high(page: Page):
    login_page = LoginPage(page)
    inventory_page = InventoryPage(page)

    login_page.goto()
    login_page.login("standard_user", "secret_sauce")
    inventory_page.sort_by("lohi")

    prices = inventory_page.get_all_prices()
    assert prices == sorted(prices)
    assert prices[0] == 7.99
    assert prices[-1] == 49.99


# TC-05: Checkout Step 1 with all required fields blank (Edge Case)
def test_tc05_checkout_blank_required_fields(page: Page):
    login_page = LoginPage(page)
    inventory_page = InventoryPage(page)
    checkout_page = CheckoutPage(page)

    login_page.goto()
    login_page.login("standard_user", "secret_sauce")
    inventory_page.add_backpack_to_cart()
    inventory_page.open_cart()

    checkout_page.start_checkout()
    checkout_page.fill_shipping_info("", "", "")

    expect(page).to_have_url(re.compile(r".*/checkout-step-one\.html"))
    expect(checkout_page.error_banner).to_be_visible()
    expect(checkout_page.error_banner).to_have_text("Error: First Name is required")


# TC-11: Login with valid username and incorrect password (Negative)
def test_tc11_invalid_password(page: Page):
    login_page = LoginPage(page)

    login_page.goto()
    login_page.login("standard_user", "wrong_password")

    expect(page).to_have_url("https://www.saucedemo.com/")
    expect(login_page.error_banner).to_be_visible()
    expect(login_page.error_banner).to_contain_text(
        "Epic sadface: Username and password do not match any user in this service"
    )


# TC-12: Login with locked_out_user account (Negative)
def test_tc12_locked_out_user(page: Page):
    login_page = LoginPage(page)

    login_page.goto()
    login_page.login("locked_out_user", "secret_sauce")

    expect(page).to_have_url("https://www.saucedemo.com/")
    expect(login_page.error_banner).to_be_visible()
    expect(login_page.error_banner).to_contain_text("Epic sadface: Sorry, this user has been locked out.")



# TC-07: Reset app state clears the cart
def test_tc07_reset_app_state(page: Page):
    # 1. Log in as standard_user
    page.goto("https://saucedemo.com")
    page.locator('[data-test="username"]').fill("standard_user")
    page.locator('[data-test="password"]').fill("secret_sauce")
    page.locator('[data-test="login-button"]').click()

    # 2. Add an item to the cart
    page.locator('[data-test="add-to-cart-sauce-labs-backpack"]').click()
    expect(page.locator('[data-test="shopping-cart-badge"]')).to_have_text("1")

    # 3. Open the menu and click "Reset App State"
    page.locator("#react-burger-menu-btn").click()
    page.locator('[data-test="reset-sidebar-link"]').click()

    # 4. Cart badge should be gone
    expect(page.locator('[data-test="shopping-cart-badge"]')).to_be_hidden()