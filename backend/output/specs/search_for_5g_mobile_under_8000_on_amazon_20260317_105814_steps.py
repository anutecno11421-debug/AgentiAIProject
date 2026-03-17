import pytest
from pytest_bdd import given, when, then, parsers
from playwright.sync_api import Page, expect


# Step Definitions for: Search for 5g mobile under 8000 on Amazon
# URL: https://www.amazon.in/
# Auto-generated — 2026-03-17 10:58


@pytest.fixture
def browser_page(playwright):
    browser = playwright.chromium.launch(headless=False)
    page = browser.new_page()
    page.goto("https://www.amazon.in/")
    yield page
    browser.close()


@given(parsers.parse("I am on the Amazon homepage"))
def i_am_on_the_amazon_homepage(browser_page):
    browser_page.goto("https://www.amazon.in")


@when(parsers.parse("I enter '5g mobile under 8000' in the search field"))
def i_enter__5g_mobile_under_8000__in_the_search_field(browser_page):
    browser_page.get_by_label("search field").fill("5g mobile under 8000")
    # Alternatively: browser_page.get_by_placeholder("search field").fill("5g mobile under 8000")


@when(parsers.parse("I click the search button"))
def i_click_the_search_button(browser_page):
    browser_page.get_by_role("button", name="search button").click()
    # Alternatively: browser_page.get_by_text("search button").click()


@then(parsers.parse("the search results page is loaded"))
def the_search_results_page_is_loaded(browser_page):
    expect(browser_page.get_by_text("search results page")).to_be_visible()


@when(parsers.parse("at least one product is displayed in the search results"))
def at_least_one_product_is_displayed_in_the_search_results(browser_page):
    expect(browser_page.get_by_text("product list")).to_be_visible()

