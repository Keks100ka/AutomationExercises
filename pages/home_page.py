from playwright.sync_api import Page
from pages.base_page import BasePage


class HomePage(BasePage):
    """Главная страница automationexercise.com."""

    def __init__(self, page: Page):
        super().__init__(page)
        # Навигация
        self.signup_login_link = page.get_by_role("link", name="Signup / Login")
        self.products_link = page.get_by_role("link", name="Products")
        self.cart_link = page.locator("a[href='/view_cart']").first
        self.test_cases_link = page.get_by_role("link", name="Test Cases", exact=True).first
        self.contact_us_link = page.get_by_role("link", name="Contact us")
        self.logout_link = page.get_by_role("link", name="Logout")
        self.delete_account_link = page.get_by_role("link", name="Delete Account")
        # Индикатор входа
        self.logged_in_as = page.get_by_text("Logged in as")
        self.subscription_title = page.get_by_role("heading", name="Subscription")
        self.subscription_email = page.locator("#susbscribe_email")
        self.subscribe_button = page.locator("#subscribe")
        self.subscription_success = page.get_by_text("You have been successfully subscribed!")
        self.category_sidebar = page.locator(".panel-group")
        self.women_category = page.locator("a[href='#Women']")
        self.men_category = page.locator("a[href='#Men']")
        self.women_tops = page.locator("a[href='/category_products/2']")
        self.men_tshirts = page.locator("a[href='/category_products/3']")
        self.recommended_title = page.get_by_text("recommended items", exact=False)
        self.recommended_products = page.locator("#recommended-item-carousel .product-image-wrapper")
        self.recommended_add_buttons = page.locator("#recommended-item-carousel .add-to-cart")
        self.scroll_up_button = page.locator("#scrollUp")
        self.hero_heading = page.get_by_role(
            "heading", name="Full-Fledged practice website for Automation Engineers", exact=True
        ).first
        self.category_title = page.locator("h2.title")
        self.modal_view_cart_link = page.get_by_text("View Cart", exact=True)

    def open(self):
        super().open("/")
        return self

    def go_to_signup_login(self):
        self.click(self.signup_login_link)
        return self

    def go_to_products(self):
        self.click(self.products_link)
        return self

    def go_to_cart(self):
        self.click(self.cart_link)
        return self

    def subscribe(self, email: str):
        self.fill(self.subscription_email, email)
        self.click(self.subscribe_button)
        return self

    def open_women_tops(self):
        self.click(self.women_category)
        self.click(self.women_tops)
        return self

    def open_men_tshirts(self):
        self.click(self.men_category)
        self.click(self.men_tshirts)
        return self

    def expect_category_title(self, title: str):
        self.expect_text(self.category_title, title)
        return self

    def add_recommended_product(self, index: int = 0):
        product = self.recommended_products.nth(index)
        product.hover()
        product.locator(".add-to-cart").first.click()
        return self

    def view_cart_from_modal(self):
        self.click(self.modal_view_cart_link)
        return self

    def scroll_to_bottom(self):
        self.subscription_title.scroll_into_view_if_needed()
        return self

    def scroll_to_top_with_arrow(self):
        self.click(self.scroll_up_button)
        return self

    def scroll_to_top(self):
        self.page.keyboard.press("Home")
        return self

    def go_to_test_cases(self):
        self.click(self.test_cases_link)
        return self

    def go_to_contact_us(self):
        self.click(self.contact_us_link)
        self.page.wait_for_load_state("domcontentloaded")
        return self

    def logout(self):
        self.click(self.logout_link)
        return self

    def delete_account(self):
        self.click(self.delete_account_link)
        return self
