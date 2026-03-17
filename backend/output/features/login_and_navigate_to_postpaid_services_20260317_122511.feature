Feature: Login and Navigate to Postpaid Services
Scenario: Successful login and navigation
Given I navigate to https://qa.trustonic-alps.com/login
When I enter anitha.amala in the username field
And I enter Trustonic@$20 in the password field
And I enter qa_automation in the domain field
And I click on the Login button
And I wait for the page to load
When I search for Postpaid Services
And I click on Postpaid Services
Then I should see the Postpaid Services page