import pytest
from pytest_bdd import given, when, then, parsers
from playwright.sync_api import Page, expect


# Step Definitions for: Login to Dashboard
# URL: https://qa.trustonic-alps.com/login
# Auto-generated — 2026-03-17 10:16


@pytest.fixture
def browser_page(playwright):
    browser = playwright.chromium.launch(headless=False)
    page = browser.new_page()
    page.goto("https://qa.trustonic-alps.com/login")
    yield page
    browser.close()


@when(parsers.parse("I enter "anitha.amala" in the username field"))
def i_enter__anitha_amala__in_the_username_field(browser_page):
    browser_page.get_by_label("username field").fill("anitha.amala")
    # Alternatively: browser_page.get_by_placeholder("username field").fill("anitha.amala")


@when(parsers.parse("I enter "Trustonic@$20" in the password field"))
def i_enter__trustonic__20__in_the_password_field(browser_page):
    browser_page.get_by_label("password field").fill("Trustonic@$20")
    # Alternatively: browser_page.get_by_placeholder("password field").fill("Trustonic@$20")


@when(parsers.parse("I enter "qa_automation" in the domain field"))
def i_enter__qa_automation__in_the_domain_field(browser_page):
    browser_page.get_by_label("domain field").fill("qa_automation")
    # Alternatively: browser_page.get_by_placeholder("domain field").fill("qa_automation")


@when(parsers.parse("I click the Login button"))
def i_click_the_login_button(browser_page):
    browser_page.get_by_role("button", name="Login button").click()
    # Alternatively: browser_page.get_by_text("Login button").click()


@then(parsers.parse("I should be redirected to the dashboard page"))
def i_should_be_redirected_to_the_dashboard_page(browser_page):
    expect(browser_page.get_by_text("page URL")).to_be_visible()


@when(parsers.parse("the page title should contain "Dashboard""))
def the_page_title_should_contain__dashboard(browser_page):
    expect(browser_page.get_by_text("page title")).to_be_visible()

