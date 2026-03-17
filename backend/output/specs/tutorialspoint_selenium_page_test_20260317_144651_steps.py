// Import necessary libraries
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# Define step functions
@given("I am on the Tutorialspoint Selenium page")
def step_impl(context):
    context.driver = webdriver.Chrome()
    context.driver.get("https://www.tutorialspoint.com/selenium/index.htm")

@when("I click on the selenium-Installation link")
def step_impl(context):
    WebDriverWait(context.driver, 10).until(EC.element_to_be_clickable((By.LINK_TEXT, "selenium-Installation"))).click()

@then("I click on the Quiz button")
def step_impl(context):
    WebDriverWait(context.driver, 10).until(EC.element_to_be_clickable((By.LINK_TEXT, "Quiz"))).click()

