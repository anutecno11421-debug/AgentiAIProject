Feature: Login and Navigate to Postpaid Services
Scenario: Successful login and navigation
Given I am on the login page
When I enter 'anitha.amala' into the username field
And I enter 'Trustonic@$20' into the password field
And I enter 'qa_automation' into the domain field
And I click the signin button
And I click the postpaid services button
Then I should see the postpaid services page