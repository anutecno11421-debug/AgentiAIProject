Feature: Login to Web Application
Scenario: Successful Login
Given I am on the login page
When I enter username 'anitha.amala'
And I enter password 'Trustonic@$20'
And I click on the login button
Then I should be redirected to the dashboard page

Scenario: Invalid Login
Given I am on the login page
When I enter invalid username
And I enter invalid password
And I click on the login button
Then I should see an error message 'Invalid username or password'