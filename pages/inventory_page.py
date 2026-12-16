from playwright.sync_api import Page

class InventoryPage:
    def __init__(self, page: Page):
        self.page = page
        self.inventory_items = page.locator(".inventory_item")
        self.item_prices = page.locator(".inventory_item_price")
        self.sort_dropdown = page.locator('[data-test="product-sort-container"]')
        self.cart_badge = page.locator(".shopping_cart_badge")
        self.cart_link = page.locator(".shopping_cart_link")

    def add_backpack_to_cart(self):
        self.page.locator('[data-test="add-to-cart-sauce-labs-backpack"]').click()

    def remove_backpack_button(self):
        return self.page.locator('[data-test="remove-sauce-labs-backpack"]')

    def sort_by(self, option_value: str):
        # e.g., "lohi" for Price (low to high)
        self.sort_dropdown.select_option(option_value)

    def get_all_prices(self) -> list[float]:
        raw_prices = self.item_prices.all_inner_texts()
        return [float(price.replace("$", "")) for price in raw_prices]

    def open_cart(self):
        self.cart_link.click()