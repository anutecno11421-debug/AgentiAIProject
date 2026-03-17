import pytest
from pytest_bdd import given, when, then, parsers
from playwright.sync_api import Page, expect


# Step Definitions for: Login to Application
# URL: https://qa.trustonic-alps.com/login
# Auto-generated — 2026-03-16 15:21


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


@when(parsers.parse("I enter username as 'anitha.amala'"))
def i_enter_username_as__anitha_amala(browser_page):
    browser_page.get_by_label("username input field").fill("anitha.amala")
    # Alternatively: browser_page.get_by_placeholder("username input field").fill("anitha.amala")


@when(parsers.parse("I enter password as 'Trustonic@$20'"))
def i_enter_password_as__trustonic__20(browser_page):
    browser_page.get_by_label("password input field").fill("Trustonic@$20")
    # Alternatively: browser_page.get_by_placeholder("password input field").fill("Trustonic@$20")


@when(parsers.parse("I select domain as 'qa_automation'"))
def i_select_domain_as__qa_automation(browser_page):
    browser_page.get_by_label("domain input field").fill("qa_automation")
    # Alternatively: browser_page.get_by_placeholder("domain input field").fill("qa_automation")


@when(parsers.parse("I click on the login button"))
def i_click_on_the_login_button(browser_page):
    browser_page.get_by_role("button", name="login button").click()
    # Alternatively: browser_page.get_by_text("login button").click()


@then(parsers.parse("I should see a successful login message"))
def i_should_see_a_successful_login_message(browser_page):
    expect(browser_page.get_by_text("login success message")).to_be_visible()

