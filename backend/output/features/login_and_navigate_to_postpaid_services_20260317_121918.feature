Feature: Login and Navigate to Postpaid Services
Scenario: Successful login and navigation
Given I navigate to the login page
When I enter username 'anitha.amala'
And I enter password 'Trustonic@$20'
And I select domain 'qa_automation'
And I click on the Login button
Then I wait for Postpaid Services link to be visible
When I click on Postpaid Services