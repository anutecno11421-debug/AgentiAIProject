import pytest
from pytest_bdd import given, when, then, parsers
from playwright.sync_api import Page, expect


# Step Definitions for: Search and Add iPhone to Cart on Amazon
# URL: https://www.amazon.in/
# Auto-generated — 2026-03-17 11:03


@pytest.fixture
def browser_page(playwright):
    browser = playwright.chromium.launch(headless=False)
    page = browser.new_page()
    page.goto("https://www.amazon.in/")
    yield page
    browser.close()


@given(parsers.parse("I am on the Amazon homepage"))
def i_am_on_the_amazon_homepage(browser_page):
    browser_page.goto("https://www.amazon.in/")


@when(parsers.parse("I search for 'iphone'"))
def i_search_for__iphone(browser_page):
    browser_page.get_by_label("search bar").fill("iphone")
    # Alternatively: browser_page.get_by_placeholder("search bar").fill("iphone")


@when(parsers.parse("I click the search button"))
def i_click_the_search_button(browser_page):
    browser_page.get_by_role("button", name="search button").click()
    # Alternatively: browser_page.get_by_text("search button").click()


@then(parsers.parse("I check if the first product price is above 100000"))
def i_check_if_the_first_product_price_is_above_100000(browser_page):
    expect(browser_page.get_by_text("first product price")).to_be_visible()


@when(parsers.parse("I click the first product if its price is above 100000"))
def i_click_the_first_product_if_its_price_is_above_100000(browser_page):
    browser_page.get_by_role("button", name="first product").click()
    # Alternatively: browser_page.get_by_text("first product").click()


@when(parsers.parse("I scroll down the page 3 times if the first product price is not above 100000"))
def i_scroll_down_the_page_3_times_if_the_first_product_price_is(browser_page):
    browser_page.get_by_text("page").scroll_into_view_if_needed()


@then(parsers.parse("I check the prices of the products on the page"))
def i_check_the_prices_of_the_products_on_the_page(browser_page):
    expect(browser_page.get_by_text("product prices")).to_be_visible()


@when(parsers.parse("I click the next page button if no product with price above 100000 is found"))
def i_click_the_next_page_button_if_no_product_with_price_above(browser_page):
    browser_page.get_by_role("button", name="next page button").click()
    # Alternatively: browser_page.get_by_text("next page button").click()


@when(parsers.parse("I click the product with price above 100000 when found"))
def i_click_the_product_with_price_above_100000_when_found(browser_page):
    browser_page.get_by_role("button", name="product with price above 100000").click()
    # Alternatively: browser_page.get_by_text("product with price above 100000").click()


@when(parsers.parse("I add the product to cart"))
def i_add_the_product_to_cart(browser_page):
    browser_page.get_by_role("button", name="add to cart button").click()
    # Alternatively: browser_page.get_by_text("add to cart button").click()

