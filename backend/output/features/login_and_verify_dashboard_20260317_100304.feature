Feature: Login and Verify Dashboard
Scenario: Successful login and dashboard display
Given I am on the login page
When I enter 'anitha.amala@dragonflytest.com' into the username field
And I enter 'Testing@12345' into the password field
And I click the login button
And I click the continue button
Then I should see the dashboard page