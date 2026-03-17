Feature: Login to Application
Scenario: Successful login
Given I am on the login page
When I enter username 'anitha.amala'
And I enter password 'Trustonic@$20'
And I select domain 'qa_automation'
And I click on the login button
Then I should see a successful login message