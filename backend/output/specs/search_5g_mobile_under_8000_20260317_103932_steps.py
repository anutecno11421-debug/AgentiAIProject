import pytest
from pytest_bdd import given, when, then, parsers
from playwright.sync_api import Page, expect


# Step Definitions for: Search 5G Mobile Under 8000
# URL: https://www.amazon.in/
# Auto-generated — 2026-03-17 10:39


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


@when(parsers.parse("I enter '5g mobile under 8000' in the search field"))
def i_enter__5g_mobile_under_8000__in_the_search_field(browser_page):
    browser_page.get_by_label("search input field").fill("5g mobile under 8000")
    # Alternatively: browser_page.get_by_placeholder("search input field").fill("5g mobile under 8000")


@when(parsers.parse("I click on the search button"))
def i_click_on_the_search_button(browser_page):
    browser_page.get_by_role("button", name="search button").click()
    # Alternatively: browser_page.get_by_text("search button").click()


@then(parsers.parse("I should see the search result page with '5g mobile under 8000'"))
def i_should_see_the_search_result_page_with__5g_mobile_under_80(browser_page):
    expect(browser_page.get_by_text("search result page")).to_be_visible()

