Feature: Login and Search Postpaid Services
Scenario: Successful login and search
Given I navigate to https://qa.trustonic-alps.com/login
When I enter anitha.amala in the username field
And I enter Trustonic@$20 in the password field
And I enter qa_automation in the domain field
And I click the Login button
And I wait for the page to load
When I search for Postpaid Services
Then I should see the search results