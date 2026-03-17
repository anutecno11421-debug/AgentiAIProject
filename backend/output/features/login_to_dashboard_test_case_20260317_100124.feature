Feature: Login to Dashboard
Scenario: Successful login
Given I am on the login page
When I enter username 'anitha.amala@dragonflytest.com'
And I enter password 'Testing@12345'
And I click on the login button
And I click on the continue button
Then I should see the dashboard page