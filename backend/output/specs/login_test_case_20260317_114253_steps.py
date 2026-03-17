import pytest
from pytest_bdd import given, when, then, parsers
from playwright.sync_api import Page, expect


# Step Definitions for: Login Test Case
# URL: https://app.crudexpert.com/login
# Auto-generated — 2026-03-17 11:42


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


@when(parsers.parse("I enter my username as 'prathyusha.bandi@dragonflytest.com'"))
def i_enter_my_username_as__prathyusha_bandi_dragonflytest_com(browser_page):
    browser_page.get_by_label("email input field").fill("prathyusha.bandi@dragonflytest.com")
    # Alternatively: browser_page.get_by_placeholder("email input field").fill("prathyusha.bandi@dragonflytest.com")


@when(parsers.parse("I enter my password as 'Testing@123'"))
def i_enter_my_password_as__testing_123(browser_page):
    browser_page.get_by_label("password input field").fill("Testing@123")
    # Alternatively: browser_page.get_by_placeholder("password input field").fill("Testing@123")


@when(parsers.parse("I click on the login button"))
def i_click_on_the_login_button(browser_page):
    browser_page.get_by_role("button", name="login button").click()
    # Alternatively: browser_page.get_by_text("login button").click()


@then(parsers.parse("I should see the dashboard or a success message"))
def i_should_see_the_dashboard_or_a_success_message(browser_page):
    expect(browser_page.get_by_text("login success message or dashboard")).to_be_visible()

