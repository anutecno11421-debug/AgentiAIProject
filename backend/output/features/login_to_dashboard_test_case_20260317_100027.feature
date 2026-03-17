Feature: Login to Dashboard
Scenario: Successful login
Given I am on the login page
When I enter 'anitha.amala@dragonflytest.com' into the username field
And I enter 'Testing@12345' into the password field
And I click the login button
Then I should see the dashboard page