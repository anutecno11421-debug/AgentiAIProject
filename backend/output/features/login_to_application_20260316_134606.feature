Feature: Login to Application
Scenario: Successful login
Given I navigate to the login page
When I enter the username 'anitha.amala'
And I enter the password 'Trustonic@$20'
And I select the domain 'qa_automation'
And I click the login button
Then I should be logged in successfully