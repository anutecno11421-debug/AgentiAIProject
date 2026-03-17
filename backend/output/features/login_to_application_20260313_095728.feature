Feature: Login to Application
Scenario: Successful Login
Given I navigate to https://qa.trustonic-alps.com/login
When I enter anitha.amala into the username field
And I enter Trustonic@$20 into the password field
And I click the login button
Then I should see a successful login message or be redirected to the dashboard