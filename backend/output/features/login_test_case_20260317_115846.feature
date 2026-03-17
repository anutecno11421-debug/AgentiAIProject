Feature: Login
Scenario: Successful login
Given I am on the login page
When I enter "anitha.amala@dragonflytest.com" into the username field
And I enter "Saiprathyusha@123" into the password field
And I click the login button
Then I should see the dashboard page