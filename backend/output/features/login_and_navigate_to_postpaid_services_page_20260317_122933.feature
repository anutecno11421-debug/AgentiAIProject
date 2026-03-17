Feature: Login and Navigate to Postpaid Services Page
Given I am on the login page
When I enter valid username
And I enter valid password
And I select domain as qa_automation
And I click on Login button
Then I should be successfully logged in
When I search for Postpaid Services
And I click on Postpaid Services
Then I should see the Postpaid Services page