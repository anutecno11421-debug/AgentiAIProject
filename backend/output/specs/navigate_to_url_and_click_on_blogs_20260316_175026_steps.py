import pytest
from pytest_bdd import given, when, then, parsers
from playwright.sync_api import Page, expect


# Step Definitions for: Navigate to URL and Click on Blogs
# URL: https://rameshsoft.com
# Auto-generated — 2026-03-16 17:50


@pytest.fixture
def browser_page(playwright):
    browser = playwright.chromium.launch(headless=False)
    page = browser.new_page()
    page.goto("https://rameshsoft.com")
    yield page
    browser.close()


@given(parsers.parse("I navigate to https://rameshsoft.com"))
def i_navigate_to_https___rameshsoft_com(browser_page):
    browser_page.goto("https://rameshsoft.com")


@when(parsers.parse("I click on the 'Blogs' link"))
def i_click_on_the__blogs__link(browser_page):
    browser_page.get_by_role("button", name="Blogs link or button").click()
    # Alternatively: browser_page.get_by_text("Blogs link or button").click()


@then(parsers.parse("I should see the 'Blogs' page"))
def i_should_see_the__blogs__page(browser_page):
    expect(browser_page.get_by_text("Blogs page title or header")).to_be_visible()

