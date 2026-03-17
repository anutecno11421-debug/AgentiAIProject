import pytest
from pytest_bdd import given, when, then, parsers
from playwright.sync_api import Page, expect


# Step Definitions for: Login Test Case
# URL: https://app.crudexpert.com/login
# Auto-generated — 2026-03-17 12:00


@pytest.fixture
def browser_page(playwright):
    browser = playwright.chromium.launch(headless=False)
    page = browser.new_page()
    page.goto("https://app.crudexpert.com/login")
    yield page
    browser.close()


@given(parsers.parse("I enter "prathyusha.bandi@dragonflytest.com" in the username field"))
def i_enter__prathyusha_bandi_dragonflytest_com__in_the_username(browser_page):
    browser_page.get_by_label("username input field").fill("prathyusha.bandi@dragonflytest.com")
    # Alternatively: browser_page.get_by_placeholder("username input field").fill("prathyusha.bandi@dragonflytest.com")


@when(parsers.parse("I enter "Saiprathyusha@123" in the password field"))
def i_enter__saiprathyusha_123__in_the_password_field(browser_page):
    browser_page.get_by_label("password input field").fill("Saiprathyusha@123")
    # Alternatively: browser_page.get_by_placeholder("password input field").fill("Saiprathyusha@123")


@when(parsers.parse("I click the login button"))
def i_click_the_login_button(browser_page):
    browser_page.get_by_role("button", name="login button").click()
    # Alternatively: browser_page.get_by_text("login button").click()

