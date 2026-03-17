Feature: Login and Navigate to Postpaid Services
Scenario: Successful login and navigation
Given I navigate to the login page
When I enter the username 'anitha.amala'
And I enter the password 'Trustonic@$20'
And I select the domain 'qa_automation'
And I click the Login button
And I wait for the page to load
When I search for 'Postpaid Services'
And I click on the Postpaid Services link/button
Then I should see the Postpaid Services page