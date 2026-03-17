import pytest
from pytest_bdd import given, when, then, parsers
from playwright.sync_api import Page, expect


# Step Definitions for: Login and Navigate to Postpaid Services
# URL: https://qa.trustonic-alps.com/login
# Auto-generated — 2026-03-17 12:32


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


@when(parsers.parse("I enter username 'anitha.amala'"))
def i_enter_username__anitha_amala(browser_page):
    browser_page.get_by_label("username input field").fill("anitha.amala")
    # Alternatively: browser_page.get_by_placeholder("username input field").fill("anitha.amala")


@when(parsers.parse("I enter password 'Trustonic@$20'"))
def i_enter_password__trustonic__20(browser_page):
    browser_page.get_by_label("password input field").fill("Trustonic@$20")
    # Alternatively: browser_page.get_by_placeholder("password input field").fill("Trustonic@$20")


@when(parsers.parse("I select domain 'qa_automation'"))
def i_select_domain__qa_automation(browser_page):
    browser_page.get_by_label("domain dropdown").select_option("qa_automation")


@when(parsers.parse("I click on the Login button"))
def i_click_on_the_login_button(browser_page):
    browser_page.get_by_role("button", name="Login button").click()
    # Alternatively: browser_page.get_by_text("Login button").click()


@then(parsers.parse("I should be logged in successfully"))
def i_should_be_logged_in_successfully(browser_page):
    expect(browser_page.get_by_text("successful login verification element")).to_be_visible()


@when(parsers.parse("I search for 'Postpaid Services'"))
def i_search_for__postpaid_services(browser_page):
    browser_page.get_by_label("search input field").fill("Postpaid Services")
    # Alternatively: browser_page.get_by_placeholder("search input field").fill("Postpaid Services")


@when(parsers.parse("I click on 'Postpaid Services'"))
def i_click_on__postpaid_services(browser_page):
    browser_page.get_by_role("button", name="Postpaid Services link").click()
    # Alternatively: browser_page.get_by_text("Postpaid Services link").click()


@then(parsers.parse("the Postpaid Services page should be displayed"))
def the_postpaid_services_page_should_be_displayed(browser_page):
    expect(browser_page.get_by_text("Postpaid Services page title or header")).to_be_visible()

