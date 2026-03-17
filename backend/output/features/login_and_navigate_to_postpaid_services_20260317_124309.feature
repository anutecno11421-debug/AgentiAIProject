Feature: Login and Navigate to Postpaid Services
Scenario: Successful login and navigation
Given I am on the login page
When I enter username as "anitha.amala"
And I enter password as "Trustonic@$20"
And I enter domain as "qa_automation"
And I click on the Login button
Then I should see the dashboard or a successful login message
And I wait for the page to load
When I click on the Postpaid Services link
Then I should see the Postpaid Services page