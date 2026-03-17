import pytest
from pytest_bdd import given, when, then, parsers
from playwright.sync_api import Page, expect


# Step Definitions for: Navigate to URL and click on blog
# URL: https://rameshsoft.com
# Auto-generated — 2026-03-16 18:03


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


@when(parsers.parse("I click on the blog link"))
def i_click_on_the_blog_link(browser_page):
    browser_page.get_by_role("button", name="blog link").click()
    # Alternatively: browser_page.get_by_text("blog link").click()


@then(parsers.parse("the blog page is displayed"))
def the_blog_page_is_displayed(browser_page):
    expect(browser_page.get_by_text("blog page")).to_be_visible()

