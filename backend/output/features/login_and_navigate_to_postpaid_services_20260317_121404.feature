Feature: Login and Navigate to Postpaid Services
Scenario: Successful login and navigation
Given I am on the login page
When I enter username as "anitha.amala"
And I enter password as "Trustonic@$20"
And I select domain as "qa_automation"
And I click on signin button
And I wait for the page to load
When I click on Postpaid Services
Then I should see the Postpaid Services page