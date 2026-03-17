Feature: Login to Application
Scenario: Successful login
Given I am on the login page
When I enter "anitha.amala" into the username field
And I enter "Trustonic@$20" into the password field
And I enter "qa_automation" into the domain field
And I click the signin button
Then I should be logged in successfully