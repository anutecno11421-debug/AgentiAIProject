Feature: Login and Navigate to Postpaid Services
Scenario: Successful login and navigation
Given I am on the login page
When I enter username 'anitha.amala'
And I enter password 'Trustonic@$20'
And I select domain 'qa_automation'
And I click on the Login button
Then I should be logged in successfully
When I search for 'Postpaid Services'
And I click on 'Postpaid Services'
Then the Postpaid Services page should be displayed