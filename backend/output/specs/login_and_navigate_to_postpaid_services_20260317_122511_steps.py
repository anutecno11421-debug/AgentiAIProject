import pytest
from pytest_bdd import given, when, then, parsers
from playwright.sync_api import Page, expect


# Step Definitions for: Login and Navigate to Postpaid Services
# URL: https://qa.trustonic-alps.com/login
# Auto-generated — 2026-03-17 12:25


@pytest.fixture
def browser_page(playwright):
    browser = playwright.chromium.launch(headless=False)
    page = browser.new_page()
    page.goto("https://qa.trustonic-alps.com/login")
    yield page
    browser.close()


@given(parsers.parse("I navigate to https://qa.trustonic-alps.com/login"))
def i_navigate_to_https___qa_trustonic_alps_com_login(browser_page):
    browser_page.goto("https://qa.trustonic-alps.com/login")


@when(parsers.parse("I enter anitha.amala in the username field"))
def i_enter_anitha_amala_in_the_username_field(browser_page):
    browser_page.get_by_label("username input field").fill("anitha.amala")
    # Alternatively: browser_page.get_by_placeholder("username input field").fill("anitha.amala")


@when(parsers.parse("I enter Trustonic@$20 in the password field"))
def i_enter_trustonic__20_in_the_password_field(browser_page):
    browser_page.get_by_label("password input field").fill("Trustonic@$20")
    # Alternatively: browser_page.get_by_placeholder("password input field").fill("Trustonic@$20")


@when(parsers.parse("I enter qa_automation in the domain field"))
def i_enter_qa_automation_in_the_domain_field(browser_page):
    browser_page.get_by_label("domain input field").fill("qa_automation")
    # Alternatively: browser_page.get_by_placeholder("domain input field").fill("qa_automation")


@when(parsers.parse("I click on the Login button"))
def i_click_on_the_login_button(browser_page):
    browser_page.get_by_role("button", name="Login button").click()
    # Alternatively: browser_page.get_by_text("Login button").click()


@when(parsers.parse("I wait for the page to load"))
def i_wait_for_the_page_to_load(browser_page):
    browser_page.wait_for_timeout(1000)


@when(parsers.parse("I search for Postpaid Services"))
def i_search_for_postpaid_services(browser_page):
    pass  # TODO: implement search on search bar


@when(parsers.parse("I click on Postpaid Services"))
def i_click_on_postpaid_services(browser_page):
    browser_page.get_by_role("button", name="Postpaid Services link").click()
    # Alternatively: browser_page.get_by_text("Postpaid Services link").click()

