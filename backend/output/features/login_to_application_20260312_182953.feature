Feature: Login to Application
Scenario: Successful login
Given I am on the login page
When I enter "anitha.amala" into the username field
And I enter "Trustonic@$20" into the password field
And I click the login button
Then I should see the dashboard or a successful login message