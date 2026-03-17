import pytest
from pytest_bdd import given, when, then, parsers
from playwright.sync_api import Page, expect


# Step Definitions for: Login to Application
# URL: https://qa.trustonic-alps.com/login
# Auto-generated — 2026-03-16 15:19


@pytest.fixture
def browser_page(playwright):
    browser = playwright.chromium.launch(headless=False)
    page = browser.new_page()
    page.goto("https://qa.trustonic-alps.com/login")
    yield page
    browser.close()


@when(parsers.parse("navigate login page"))
def navigate_login_page(browser_page):
    browser_page.goto("https://qa.trustonic-alps.com/login")


@when(parsers.parse("type username input field"))
def type_username_input_field(browser_page):
    browser_page.get_by_label("username input field").fill("anitha.amala")
    # Alternatively: browser_page.get_by_placeholder("username input field").fill("anitha.amala")


@when(parsers.parse("type password input field"))
def type_password_input_field(browser_page):
    browser_page.get_by_label("password input field").fill("Trustonic@$20")
    # Alternatively: browser_page.get_by_placeholder("password input field").fill("Trustonic@$20")


@when(parsers.parse("type domain input field"))
def type_domain_input_field(browser_page):
    browser_page.get_by_label("domain input field").fill("qa_automation")
    # Alternatively: browser_page.get_by_placeholder("domain input field").fill("qa_automation")


@when(parsers.parse("click login button"))
def click_login_button(browser_page):
    browser_page.get_by_role("button", name="login button").click()
    # Alternatively: browser_page.get_by_text("login button").click()

