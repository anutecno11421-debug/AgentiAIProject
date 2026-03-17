Feature: Login and Navigate to Postpaid Services
Scenario: Successful login and navigation
Given I am on the login page
When I enter username 'anitha.amala'
And I enter password 'Trustonic@$20'
And I select domain 'qa_automation'
And I click on the Login button
Then I should see a successful login message
When I click on Postpaid Services
Then I should see the Postpaid Services page