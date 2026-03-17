import pytest
from pytest_bdd import given, when, then, parsers
from playwright.sync_api import Page, expect


# Step Definitions for: Navigate to URL and click on BLOG
# URL: https://rameshsoft.com/
# Auto-generated — 2026-03-16 15:29


@pytest.fixture
def browser_page(playwright):
    browser = playwright.chromium.launch(headless=False)
    page = browser.new_page()
    page.goto("https://rameshsoft.com/")
    yield page
    browser.close()


@given(parsers.parse("I navigate to https://rameshsoft.com/"))
def i_navigate_to_https___rameshsoft_com(browser_page):
    browser_page.goto("https://rameshsoft.com/")


@when(parsers.parse("I click on the BLOG link"))
def i_click_on_the_blog_link(browser_page):
    browser_page.get_by_role("button", name="BLOG link").click()
    # Alternatively: browser_page.get_by_text("BLOG link").click()


@then(parsers.parse("I should see the BLOG page"))
def i_should_see_the_blog_page(browser_page):
    expect(browser_page.get_by_text("BLOG page")).to_be_visible()

