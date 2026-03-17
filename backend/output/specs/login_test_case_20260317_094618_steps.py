import pytest
from pytest_bdd import given, when, then, parsers
from playwright.sync_api import Page, expect


# Step Definitions for: Login Test Case
# URL: https://app.crudexpert.com/login
# Auto-generated — 2026-03-17 09:46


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


@when(parsers.parse("I enter the username 'anitha.amala@dragonflytest.com'"))
def i_enter_the_username__anitha_amala_dragonflytest_com(browser_page):
    browser_page.get_by_label("username input field").fill("anitha.amala@dragonflytest.com")
    # Alternatively: browser_page.get_by_placeholder("username input field").fill("anitha.amala@dragonflytest.com")


@when(parsers.parse("I enter the password 'Testing@12345'"))
def i_enter_the_password__testing_12345(browser_page):
    browser_page.get_by_label("password input field").fill("Testing@12345")
    # Alternatively: browser_page.get_by_placeholder("password input field").fill("Testing@12345")


@when(parsers.parse("I click the login button"))
def i_click_the_login_button(browser_page):
    browser_page.get_by_role("button", name="login button").click()
    # Alternatively: browser_page.get_by_text("login button").click()


@then(parsers.parse("I should see a successful login message or be redirected to the dashboard"))
def i_should_see_a_successful_login_message_or_be_redirected_to(browser_page):
    expect(browser_page.get_by_text("login success message or dashboard")).to_be_visible()

