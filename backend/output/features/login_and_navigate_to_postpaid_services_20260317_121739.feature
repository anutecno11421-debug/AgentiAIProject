Feature: Login and Navigate to Postpaid Services
Scenario: Successful login and navigation
Given I navigate to the login page
When I enter the username 'anitha.amala'
And I enter the password 'Trustonic@$20'
And I select the domain 'qa_automation'
And I click the Login button
Then I wait for the Postpaid Services link to be visible
When I click on the Postpaid Services link