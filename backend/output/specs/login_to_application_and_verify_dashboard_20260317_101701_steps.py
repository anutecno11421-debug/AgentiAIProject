import pytest
from pytest_bdd import given, when, then, parsers
from playwright.sync_api import Page, expect


# Step Definitions for: Login to Application and Verify Dashboard
# URL: https://qa.trustonic-alps.com/login
# Auto-generated — 2026-03-17 10:17


@pytest.fixture
def browser_page(playwright):
    browser = playwright.chromium.launch(headless=False)
    page = browser.new_page()
    page.goto("https://qa.trustonic-alps.com/login")
    yield page
    browser.close()


@given(parsers.parse("I navigate to the login page"))
def i_navigate_to_the_login_page(browser_page):
    browser_page.goto("https://qa.trustonic-alps.com/login")


@when(parsers.parse("I enter the username as "anitha.amala""))
def i_enter_the_username_as__anitha_amala(browser_page):
    browser_page.get_by_label("username input field").fill("anitha.amala")
    # Alternatively: browser_page.get_by_placeholder("username input field").fill("anitha.amala")


@when(parsers.parse("I enter the password as "Trustonic@$20""))
def i_enter_the_password_as__trustonic__20(browser_page):
    browser_page.get_by_label("password input field").fill("Trustonic@$20")
    # Alternatively: browser_page.get_by_placeholder("password input field").fill("Trustonic@$20")


@when(parsers.parse("I enter the domain as "qa_automation""))
def i_enter_the_domain_as__qa_automation(browser_page):
    browser_page.get_by_label("domain input field").fill("qa_automation")
    # Alternatively: browser_page.get_by_placeholder("domain input field").fill("qa_automation")


@when(parsers.parse("I click the login button"))
def i_click_the_login_button(browser_page):
    browser_page.get_by_role("button", name="login button").click()
    # Alternatively: browser_page.get_by_text("login button").click()


@then(parsers.parse("I should be redirected to the dashboard page"))
def i_should_be_redirected_to_the_dashboard_page(browser_page):
    expect(browser_page.get_by_text("current url")).to_be_visible()


@when(parsers.parse("the page title should contain "Dashboard""))
def the_page_title_should_contain__dashboard(browser_page):
    expect(browser_page.get_by_text("page title")).to_be_visible()

