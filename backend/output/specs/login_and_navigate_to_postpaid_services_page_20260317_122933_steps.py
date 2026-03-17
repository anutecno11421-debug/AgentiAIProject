import pytest
from pytest_bdd import given, when, then, parsers
from playwright.sync_api import Page, expect


# Step Definitions for: Login and Navigate to Postpaid Services Page
# URL: https://qa.trustonic-alps.com/login
# Auto-generated — 2026-03-17 12:29


@pytest.fixture
def browser_page(playwright):
    browser = playwright.chromium.launch(headless=False)
    page = browser.new_page()
    page.goto("https://qa.trustonic-alps.com/login")
    yield page
    browser.close()


@given(parsers.parse("I am on the login page"))
def i_am_on_the_login_page(browser_page):
    browser_page.goto("https://qa.trustonic-alps.com/login")


@when(parsers.parse("I enter valid username"))
def i_enter_valid_username(browser_page):
    browser_page.get_by_label("username input field").fill("valid_username")
    # Alternatively: browser_page.get_by_placeholder("username input field").fill("valid_username")


@when(parsers.parse("I enter valid password"))
def i_enter_valid_password(browser_page):
    browser_page.get_by_label("password input field").fill("valid_password")
    # Alternatively: browser_page.get_by_placeholder("password input field").fill("valid_password")


@when(parsers.parse("I select domain as qa_automation"))
def i_select_domain_as_qa_automation(browser_page):
    browser_page.get_by_label("domain dropdown").select_option("qa_automation")


@when(parsers.parse("I click on Login button"))
def i_click_on_login_button(browser_page):
    browser_page.get_by_role("button", name="Login button").click()
    # Alternatively: browser_page.get_by_text("Login button").click()


@then(parsers.parse("I should be successfully logged in"))
def i_should_be_successfully_logged_in(browser_page):
    expect(browser_page.get_by_text("login success message")).to_be_visible()


@when(parsers.parse("I search for Postpaid Services"))
def i_search_for_postpaid_services(browser_page):
    browser_page.get_by_label("search input field").fill("Postpaid Services")
    # Alternatively: browser_page.get_by_placeholder("search input field").fill("Postpaid Services")


@when(parsers.parse("I click on Postpaid Services"))
def i_click_on_postpaid_services(browser_page):
    browser_page.get_by_role("button", name="Postpaid Services link/button").click()
    # Alternatively: browser_page.get_by_text("Postpaid Services link/button").click()


@then(parsers.parse("I should see the Postpaid Services page"))
def i_should_see_the_postpaid_services_page(browser_page):
    expect(browser_page.get_by_text("Postpaid Services page title")).to_be_visible()

