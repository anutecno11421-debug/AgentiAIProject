Feature: Login to Application
Scenario: Successful login
Given I am on the login page
When I enter username as "anitha.amala"
And I enter password as "Trustonic@$20"
And I click on the login button
Then I should see the dashboard or a success message