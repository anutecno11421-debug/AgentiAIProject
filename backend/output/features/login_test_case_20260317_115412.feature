Feature: Login
Scenario: Successful login
Given I am on the login page
When I enter "anitha.amala@dragonflytest.com" in the username field
And I enter "Saiprathyusha@123" in the password field
And I click on the login button
Then I should see the dashboard page