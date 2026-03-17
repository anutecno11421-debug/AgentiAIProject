import pytest
from pytest_bdd import given, when, then, parsers
from playwright.sync_api import Page, expect


# Step Definitions for: Login Test Case
# URL: https://app.crudexpert.com/login
# Auto-generated — 2026-03-17 11:44


@pytest.fixture
def browser_page(playwright):
    browser = playwright.chromium.launch(headless=False)
    page = browser.new_page()
    page.goto("https://app.crudexpert.com/login")
    yield page
    browser.close()


@given(parsers.parse("I am on the login page"))
def i_am_on_the_login_page(browser_page):
    browser_page.goto("https://app.crudexpert.com/login")


@when(parsers.parse("I enter the username 'prathyusha.bandi@dragonflytest.com'"))
def i_enter_the_username__prathyusha_bandi_dragonflytest_com(browser_page):
    browser_page.get_by_label("username input field").fill("prathyusha.bandi@dragonflytest.com")
    # Alternatively: browser_page.get_by_placeholder("username input field").fill("prathyusha.bandi@dragonflytest.com")


@when(parsers.parse("I enter the password 'Saiprathyusha@123'"))
def i_enter_the_password__saiprathyusha_123(browser_page):
    browser_page.get_by_label("password input field").fill("Saiprathyusha@123")
    # Alternatively: browser_page.get_by_placeholder("password input field").fill("Saiprathyusha@123")


@when(parsers.parse("I click on the login button"))
def i_click_on_the_login_button(browser_page):
    browser_page.get_by_role("button", name="login button").click()
    # Alternatively: browser_page.get_by_text("login button").click()

