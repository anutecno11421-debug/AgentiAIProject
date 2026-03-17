import pytest
from pytest_bdd import given, when, then, parsers
from playwright.sync_api import Page, expect


# Step Definitions for: Login and Navigate to Postpaid Services
# URL: https://qa.trustonic-alps.com/login
# Auto-generated — 2026-03-17 12:23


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


@when(parsers.parse("I enter the username 'anitha.amala'"))
def i_enter_the_username__anitha_amala(browser_page):
    browser_page.get_by_label("username input field").fill("anitha.amala")
    # Alternatively: browser_page.get_by_placeholder("username input field").fill("anitha.amala")


@when(parsers.parse("I enter the password 'Trustonic@$20'"))
def i_enter_the_password__trustonic__20(browser_page):
    browser_page.get_by_label("password input field").fill("Trustonic@$20")
    # Alternatively: browser_page.get_by_placeholder("password input field").fill("Trustonic@$20")


@when(parsers.parse("I select the domain 'qa_automation'"))
def i_select_the_domain__qa_automation(browser_page):
    browser_page.get_by_label("domain input field").fill("qa_automation")
    # Alternatively: browser_page.get_by_placeholder("domain input field").fill("qa_automation")


@when(parsers.parse("I click the Login button"))
def i_click_the_login_button(browser_page):
    browser_page.get_by_role("button", name="Login button").click()
    # Alternatively: browser_page.get_by_text("Login button").click()


@when(parsers.parse("I wait for the page to load"))
def i_wait_for_the_page_to_load(browser_page):
    browser_page.wait_for_timeout(1000)


@when(parsers.parse("I search for 'Postpaid Services'"))
def i_search_for__postpaid_services(browser_page):
    browser_page.get_by_label("search input field").fill("Postpaid Services")
    # Alternatively: browser_page.get_by_placeholder("search input field").fill("Postpaid Services")


@when(parsers.parse("I click on the Postpaid Services link/button"))
def i_click_on_the_postpaid_services_link_button(browser_page):
    browser_page.get_by_role("button", name="Postpaid Services link/button").click()
    # Alternatively: browser_page.get_by_text("Postpaid Services link/button").click()

