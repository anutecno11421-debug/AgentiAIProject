import pytest
from pytest_bdd import given, when, then, parsers
from playwright.sync_api import Page, expect


# Step Definitions for: Login and Verify Dashboard Page
# URL: https://app.crudexpert.com/login
# Auto-generated — 2026-03-17 10:04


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


@when(parsers.parse("I enter 'anitha.amala@dragonflytest.com' into the username field"))
def i_enter__anitha_amala_dragonflytest_com__into_the_username_f(browser_page):
    browser_page.get_by_label("username input field").fill("anitha.amala@dragonflytest.com")
    # Alternatively: browser_page.get_by_placeholder("username input field").fill("anitha.amala@dragonflytest.com")


@when(parsers.parse("I enter 'Testing@12345' into the password field"))
def i_enter__testing_12345__into_the_password_field(browser_page):
    browser_page.get_by_label("password input field").fill("Testing@12345")
    # Alternatively: browser_page.get_by_placeholder("password input field").fill("Testing@12345")


@when(parsers.parse("I click the login button"))
def i_click_the_login_button(browser_page):
    browser_page.get_by_role("button", name="login button").click()
    # Alternatively: browser_page.get_by_text("login button").click()


@when(parsers.parse("I switch to 'Already logged in'"))
def i_switch_to__already_logged_in(browser_page):
    browser_page.get_by_role("button", name="Already logged in option").click()
    # Alternatively: browser_page.get_by_text("Already logged in option").click()


@when(parsers.parse("I click the 'Continue' button"))
def i_click_the__continue__button(browser_page):
    browser_page.get_by_role("button", name="Continue button").click()
    # Alternatively: browser_page.get_by_text("Continue button").click()


@then(parsers.parse("the dashboard page should be displayed"))
def the_dashboard_page_should_be_displayed(browser_page):
    expect(browser_page.get_by_text("dashboard page")).to_be_visible()

