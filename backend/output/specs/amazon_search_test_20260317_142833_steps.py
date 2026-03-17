import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

@given("the Amazon homepage is open")
def step_impl(context):
    context.driver.get("https://www.amazon.in/")

@when("I type {value} in the search field")
def step_impl(context, value):
    context.driver.find_element(By.ID, "twotabsearchtextbox").send_keys(value)

@when("I click the search button")
def step_impl(context):
    context.driver.find_element(By.ID, "nav-search-submit-button").click()

@then("the search results page is loaded")
def step_impl(context):
    WebDriverWait(context.driver, 10).until(EC.presence_of_element_located((By.ID, "search")))

@then("at least one product is displayed")
def step_impl(context):
    assert len(context.driver.find_elements(By.ID, "search")) > 0