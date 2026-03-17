Feature: Login
Scenario: Successful login
Given I am on the login page
When I enter username as "anitha.amala@dragonflytest.com"
And I enter password as "Testing@12345"
And I click on the login button
Then I should see the dashboard or a success message