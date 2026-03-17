Feature: Login to Application
Scenario: Successful login
Given I navigate to the login page
When I enter username as 'anitha.amala'
And I enter password as 'Trustonic@$20'
And I select domain as 'qa_automation'
And I click on the login button
Then I should see a successful login message