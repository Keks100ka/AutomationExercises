import re
import time
import pytest
from playwright.sync_api import Page, expect

from pages.home_page import HomePage
from pages.auth_page import AccountInfoPage, AuthPage
from pages.cart_page import CartPage, CheckoutPage
from pages.products_page import ProductsPage, ProductDetailPage

# ---------- TC8 ----------
def test_tc8_all_products_detail(page: Page):
    """TC8: Все продукты и страница деталей первого."""
    home = HomePage(page).open()
    home.go_to_products()

    products = ProductsPage(page)
    products.expect_url(".*products")
    products.expect_visible(products.all_products_title)

    detail = products.view_first_product()
    detail.expect_product_name("Blue Top")
    detail.expect_contains("Rs. 500")
    detail.expect_contains("Availability")
    detail.expect_contains("Condition")
    detail.expect_contains("Brand")


# ---------- TC9 ----------
def test_tc9_search_product(page: Page):
    """TC9: Поиск продукта и проверка результатов."""
    home = HomePage(page).open()
    home.go_to_products()

    products = ProductsPage(page)
    products.expect_visible(products.all_products_title)

    products.search("Top")
    products.expect_visible(products.searched_products_title)
    expect(products.product_wrappers.first).to_be_visible()


def _add_first_product(page: Page):
    products = ProductsPage(page).open()
    products.add_product(0)
    return products


def _create_checkout_user(page: Page):
    auth = AuthPage(page)
    email = f"tc14_{time.time_ns()}@test.com"
    auth.start_signup("TC Checkout User", email)
    info = AccountInfoPage(page)
    info.fill_form("Pass123", "TC", "Checkout").submit()
    info.expect_visible(info.account_created_msg)
    info.click_continue()


def test_tc10_subscription_home(page: Page):
    """TC10: подписка на главной странице."""
    home = HomePage(page).open()
    home.subscription_title.scroll_into_view_if_needed()
    home.expect_visible(home.subscription_title)
    home.subscribe(f"tc10_{time.time_ns()}@test.com")
    home.expect_visible(home.subscription_success)


def test_tc11_subscription_cart(page: Page):
    """TC11: подписка со страницы корзины."""
    HomePage(page).open().go_to_cart()
    cart = CartPage(page)
    cart.subscription_title.scroll_into_view_if_needed()
    cart.expect_visible(cart.subscription_title)
    cart.subscribe(f"tc11_{time.time_ns()}@test.com")
    cart.expect_visible(cart.subscription_success)


def test_tc12_add_products_to_cart(page: Page):
    """TC12: добавление двух товаров и проверка строк корзины."""
    products = _add_first_product(page)
    products.continue_shopping().add_product(1).view_cart()
    cart = CartPage(page)
    cart.expect_displayed()
    expect(cart.cart_rows).to_have_count(2)
    expect(cart.cart_rows.nth(0).locator(".cart_price")).to_contain_text("Rs.")
    expect(cart.cart_rows.nth(0).locator(".cart_quantity button")).to_have_text("1")
    expect(cart.cart_rows.nth(0).locator(".cart_total")).to_contain_text("Rs.")


def test_tc13_product_quantity_in_cart(page: Page):
    """TC13: добавление товара с количеством 4."""
    detail = ProductsPage(page).open().view_first_product()
    detail.set_quantity(4).add_to_cart().view_cart()
    cart = CartPage(page)
    cart.expect_displayed()
    expect(cart.cart_rows.first.locator(".cart_quantity button")).to_have_text("4")


def test_tc14_place_order_register_while_checkout(page: Page):
    """TC14: регистрация пользователя в процессе checkout и заказ."""
    _add_first_product(page).view_cart()
    CartPage(page).proceed_to_checkout()
    checkout = CheckoutPage(page)
    checkout.register_login_link.click()
    _create_checkout_user(page)
    HomePage(page).go_to_cart()
    CartPage(page).proceed_to_checkout()
    checkout = CheckoutPage(page)
    checkout.expect_order_details().place_order().pay()
    checkout.expect_visible(checkout.order_success, timeout=15000)
    HomePage(page).delete_account()
    AccountInfoPage(page).expect_visible(AccountInfoPage(page).account_deleted_msg)


def test_tc15_place_order_register_before_checkout(page: Page):
    """TC15: регистрация до добавления товара и checkout."""
    HomePage(page).open().go_to_signup_login()
    auth = AuthPage(page)
    auth.start_signup("TC15 User", f"tc15_{time.time_ns()}@test.com")
    info = AccountInfoPage(page)
    info.fill_form("Pass123", "TC15", "User").submit()
    info.click_continue()
    _add_first_product(page).view_cart()
    CartPage(page).proceed_to_checkout()
    checkout = CheckoutPage(page)
    checkout.expect_order_details().place_order().pay()
    checkout.expect_visible(checkout.order_success, timeout=15000)
    HomePage(page).delete_account()


def test_tc16_place_order_login_before_checkout(page: Page, test_user):
    """TC16: вход существующего пользователя до checkout."""
    home = HomePage(page).open()
    home.go_to_signup_login()
    AuthPage(page).login(test_user["email"], test_user["password"])
    expect(home.logged_in_as).to_be_visible()
    _add_first_product(page).view_cart()
    CartPage(page).proceed_to_checkout()
    checkout = CheckoutPage(page)
    checkout.expect_order_details().place_order().pay()
    checkout.expect_visible(checkout.order_success, timeout=15000)
    home.delete_account()


def test_tc17_remove_product_from_cart(page: Page):
    """TC17: удаление товара из корзины."""
    _add_first_product(page).view_cart()
    cart = CartPage(page)
    cart.expect_displayed()
    expect(cart.cart_rows).to_have_count(1)
    cart.remove_product()
    cart.expect_visible(cart.empty_cart)
    expect(cart.remove_buttons).to_have_count(0)


def test_tc18_view_category_products(page: Page):
    """TC18: просмотр товаров категорий Women и Men."""
    home = HomePage(page).open()
    home.expect_visible(home.category_sidebar)
    home.open_women_tops().expect_category_title("Women - Tops Products")
    home.open_men_tshirts().expect_category_title("Men - Tshirts Products")


def test_tc19_view_and_cart_brand_products(page: Page):
    """TC19: просмотр товаров двух брендов."""
    products = ProductsPage(page).open()
    products.expect_visible(products.brands_sidebar)
    products.open_brand("Polo").expect_brand_title("Polo")
    products.open_brand("H&M").expect_brand_title("H&M")


def test_tc20_search_products_and_verify_cart_after_login(page: Page, test_user):
    """TC20: найденные товары остаются в корзине после входа."""
    products = ProductsPage(page).open()
    products.search("Top")
    products.expect_visible(products.searched_products_title)
    searched_count = products.product_wrappers.count()
    products.add_all_search_results().view_cart()

    cart = CartPage(page)
    cart.expect_displayed()
    expect(cart.cart_rows).to_have_count(searched_count)

    HomePage(page).go_to_signup_login()
    AuthPage(page).login(test_user["email"], test_user["password"])
    HomePage(page).go_to_cart()
    expect(CartPage(page).cart_rows).to_have_count(searched_count)


def test_tc21_add_review_on_product(page: Page):
    """TC21: добавление отзыва к товару."""
    detail = ProductsPage(page).open().view_first_product()
    detail.expect_visible(detail.review_title)
    detail.submit_review(
        "Test Reviewer",
        f"tc21_{time.time_ns()}@test.com",
        "A useful product review.",
    )
    detail.expect_visible(detail.review_success)


def test_tc22_add_to_cart_from_recommended_items(page: Page):
    """TC22: добавление товара из Recommended items."""
    home = HomePage(page).open()
    home.scroll_to_bottom().expect_visible(home.recommended_title)
    home.add_recommended_product().view_cart_from_modal()
    cart = CartPage(page)
    cart.expect_displayed()
    expect(cart.cart_rows).to_have_count(1)


def test_tc23_verify_address_details_in_checkout(page: Page):
    """TC23: проверка адресов доставки и оплаты в checkout."""
    HomePage(page).open().go_to_signup_login()
    AuthPage(page).start_signup("TC23 User", f"tc23_{time.time_ns()}@test.com")
    info = AccountInfoPage(page)
    info.fill_form("Pass123", "TC23", "User").submit()
    info.expect_visible(info.account_created_msg)
    info.click_continue()

    _add_first_product(page).view_cart()
    CartPage(page).proceed_to_checkout()
    checkout = CheckoutPage(page)
    checkout.expect_order_details()
    expect(checkout.delivery_address).to_contain_text("TC23")
    expect(checkout.delivery_address).to_contain_text("123 St")
    expect(checkout.billing_address).to_contain_text("TC23")
    expect(checkout.billing_address).to_contain_text("123 St")
    HomePage(page).delete_account()


def test_tc24_download_invoice_after_purchase(page: Page):
    """TC24: скачивание invoice после оформления заказа."""
    _add_first_product(page).view_cart()
    CartPage(page).proceed_to_checkout()
    checkout = CheckoutPage(page)
    checkout.register_login_link.click()
    _create_checkout_user(page)
    HomePage(page).go_to_cart()
    CartPage(page).proceed_to_checkout()
    checkout = CheckoutPage(page)
    checkout.expect_order_details().place_order().pay()
    checkout.expect_visible(checkout.order_success, timeout=15000)
    download = checkout.download_invoice()
    assert "invoice" in download.suggested_filename.lower()
    checkout.click(checkout.continue_link)
    HomePage(page).delete_account()


def test_tc25_scroll_up_using_arrow(page: Page):
    """TC25: прокрутка вверх кнопкой Arrow."""
    home = HomePage(page).open()
    home.scroll_to_bottom()
    home.expect_visible(home.subscription_title)
    home.expect_visible(home.scroll_up_button)
    home.scroll_to_top_with_arrow()
    home.expect_visible(home.hero_heading)


def test_tc26_scroll_up_without_arrow(page: Page):
    """TC26: прокрутка вверх без кнопки Arrow."""
    home = HomePage(page).open()
    home.scroll_to_bottom()
    home.expect_visible(home.subscription_title)
    home.scroll_to_top()
    home.expect_visible(home.hero_heading)
