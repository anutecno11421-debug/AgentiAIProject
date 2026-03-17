import pytest
from pytest_bdd import given, when, then

@given('the username is {username}')
def step_impl(context, username):
    context.username = username

@when('the password is {password}')
def step_impl(context, password):
    context.password = password

@then('the login button is clicked')
def step_impl(context):
    # Assuming the login button is present in the context
    context.driver.find_element_by_id('login-button').click()
