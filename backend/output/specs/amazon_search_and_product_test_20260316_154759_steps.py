import pytest
from pytest_bdd import given, when, then, parsers
from playwright.sync_api import Page, expect


# Step Definitions for: Amazon Search and Product Test
# URL: https://www.amazon.in
# Auto-generated — 2026-03-16 15:47


@pytest.fixture
def browser_page(playwright):
    browser = playwright.chromium.launch(headless=False)
    page = browser.new_page()
    page.goto("https://www.amazon.in")
    yield page
    browser.close()


@when(parsers.parse("I search for 'iphone'"))
def i_search_for__iphone(browser_page):
    browser_page.get_by_label("search input field").fill("iphone")
    # Alternatively: browser_page.get_by_placeholder("search input field").fill("iphone")


@then(parsers.parse("I should see search results"))
def i_should_see_search_results(browser_page):
    expect(browser_page.get_by_text("search results")).to_be_visible()


@when(parsers.parse("I scroll through the search results"))
def i_scroll_through_the_search_results(browser_page):
    browser_page.get_by_text("search results").scroll_into_view_if_needed()


@when(parsers.parse("I filter the results by price above 50000"))
def i_filter_the_results_by_price_above_50000(browser_page):
    pass  # TODO: implement filter on price filter


@when(parsers.parse("I click on an iphone product"))
def i_click_on_an_iphone_product(browser_page):
    browser_page.get_by_role("button", name="iphone product").click()
    # Alternatively: browser_page.get_by_text("iphone product").click()


@then(parsers.parse("I should see the product page"))
def i_should_see_the_product_page(browser_page):
    expect(browser_page.get_by_text("product page")).to_be_visible()


@when(parsers.parse("I add the product to cart"))
def i_add_the_product_to_cart(browser_page):
    browser_page.get_by_role("button", name="add to cart button").click()
    # Alternatively: browser_page.get_by_text("add to cart button").click()


@then(parsers.parse("I should see the cart updated"))
def i_should_see_the_cart_updated(browser_page):
    expect(browser_page.get_by_text("cart")).to_be_visible()


@when(parsers.parse("I search for an invalid term"))
def i_search_for_an_invalid_term(browser_page):
    browser_page.get_by_label("search input field").fill("invalid term")
    # Alternatively: browser_page.get_by_placeholder("search input field").fill("invalid term")


@then(parsers.parse("I should see a no results message"))
def i_should_see_a_no_results_message(browser_page):
    expect(browser_page.get_by_text("no results message")).to_be_visible()


@when(parsers.parse("I search with an empty term"))
def i_search_with_an_empty_term(browser_page):
    browser_page.get_by_label("search input field").fill("")
    # Alternatively: browser_page.get_by_placeholder("search input field").fill("")


@then(parsers.parse("I should stay on the homepage"))
def i_should_stay_on_the_homepage(browser_page):
    expect(browser_page.get_by_text("homepage")).to_be_visible()

