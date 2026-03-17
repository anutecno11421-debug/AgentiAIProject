Feature: Login to Application
Scenario: Successful login
Given I navigate to https://qa.trustonic-alps.com/login
When I enter anitha.amala in the username field
And I enter Trustonic@$20 in the password field
And I enter qa_automation in the domain field
And I click the login button
Then I should see the application dashboard