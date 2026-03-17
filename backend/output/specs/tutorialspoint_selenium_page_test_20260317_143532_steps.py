// Import necessary libraries
import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By

# Define step definitions
@given("I am on the Tutorialspoint homepage")
def step_impl(context):
    context.driver = webdriver.Chrome()
    context.driver.get("https://www.tutorialspoint.com/selenium/index.htm")

@when("I click on the Selenium-Installation link")
def step_impl(context):
    context.driver.find_element(By.LINK_TEXT, "Selenium-Installation").click()

@then("I click on the Quiz button")
def step_impl(context):
    context.driver.find_element(By.LINK_TEXT, "Quiz").click()

# Close the browser after test execution
@pytest.teardown_request
def teardown_function(request):
    context.driver.quit()
