import pytest
from pytest_bdd import given, when, then, parsers
from playwright.sync_api import Page, expect


# Step Definitions for: Login and Navigate to Postpaid Services
# URL: https://qa.trustonic-alps.com/login
# Auto-generated — 2026-03-17 12:07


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


@when(parsers.parse("I enter 'anitha.amala' into the username field"))
def i_enter__anitha_amala__into_the_username_field(browser_page):
    browser_page.get_by_label("username input field").fill("anitha.amala")
    # Alternatively: browser_page.get_by_placeholder("username input field").fill("anitha.amala")


@when(parsers.parse("I enter 'Trustonic@$20' into the password field"))
def i_enter__trustonic__20__into_the_password_field(browser_page):
    browser_page.get_by_label("password input field").fill("Trustonic@$20")
    # Alternatively: browser_page.get_by_placeholder("password input field").fill("Trustonic@$20")


@when(parsers.parse("I enter 'qa_automation' into the domain field"))
def i_enter__qa_automation__into_the_domain_field(browser_page):
    browser_page.get_by_label("domain input field").fill("qa_automation")
    # Alternatively: browser_page.get_by_placeholder("domain input field").fill("qa_automation")


@when(parsers.parse("I click the signin button"))
def i_click_the_signin_button(browser_page):
    browser_page.get_by_role("button", name="signin button").click()
    # Alternatively: browser_page.get_by_text("signin button").click()


@when(parsers.parse("I click the postpaid services button"))
def i_click_the_postpaid_services_button(browser_page):
    browser_page.get_by_role("button", name="postpaid services button").click()
    # Alternatively: browser_page.get_by_text("postpaid services button").click()

