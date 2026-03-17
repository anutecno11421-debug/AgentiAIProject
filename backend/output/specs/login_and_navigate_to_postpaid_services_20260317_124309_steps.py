import pytest
from pytest_bdd import given, when, then, parsers
from playwright.sync_api import Page, expect


# Step Definitions for: Login and Navigate to Postpaid Services
# URL: https://qa.trustonic-alps.com/login
# Auto-generated — 2026-03-17 12:43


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


@when(parsers.parse("I enter username as "anitha.amala""))
def i_enter_username_as__anitha_amala(browser_page):
    browser_page.get_by_label("username input field").fill("anitha.amala")
    # Alternatively: browser_page.get_by_placeholder("username input field").fill("anitha.amala")


@when(parsers.parse("I enter password as "Trustonic@$20""))
def i_enter_password_as__trustonic__20(browser_page):
    browser_page.get_by_label("password input field").fill("Trustonic@$20")
    # Alternatively: browser_page.get_by_placeholder("password input field").fill("Trustonic@$20")


@when(parsers.parse("I enter domain as "qa_automation""))
def i_enter_domain_as__qa_automation(browser_page):
    browser_page.get_by_label("domain input field").fill("qa_automation")
    # Alternatively: browser_page.get_by_placeholder("domain input field").fill("qa_automation")


@when(parsers.parse("I click on the Login button"))
def i_click_on_the_login_button(browser_page):
    browser_page.get_by_role("button", name="Login button").click()
    # Alternatively: browser_page.get_by_text("Login button").click()


@then(parsers.parse("I should see the dashboard or a successful login message"))
def i_should_see_the_dashboard_or_a_successful_login_message(browser_page):
    expect(browser_page.get_by_text("successful login verification element")).to_be_visible()


@when(parsers.parse("I wait for the page to load"))
def i_wait_for_the_page_to_load(browser_page):
    browser_page.wait_for_timeout(1000)


@when(parsers.parse("I click on the Postpaid Services link"))
def i_click_on_the_postpaid_services_link(browser_page):
    browser_page.get_by_role("button", name="Postpaid Services link or button").click()
    # Alternatively: browser_page.get_by_text("Postpaid Services link or button").click()


@then(parsers.parse("I should see the Postpaid Services page"))
def i_should_see_the_postpaid_services_page(browser_page):
    expect(browser_page.get_by_text("Postpaid Services page verification element")).to_be_visible()

