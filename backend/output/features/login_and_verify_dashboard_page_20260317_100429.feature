Feature: Login and Verify Dashboard Page

Scenario: Successful login and dashboard display
Given I am on the login page
When I enter 'anitha.amala@dragonflytest.com' into the username field
And I enter 'Testing@12345' into the password field
And I click the login button
And I switch to 'Already logged in'
And I click the 'Continue' button
Then the dashboard page should be displayed