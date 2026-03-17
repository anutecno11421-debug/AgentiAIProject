Feature: Login to Dashboard
Scenario: Successful login
Given I am on the login page
When I enter "anitha.amala" in the username field
And I enter "Trustonic@$20" in the password field
And I enter "qa_automation" in the domain field
And I click the Login button
Then I should be redirected to the dashboard page
And the page title should contain "Dashboard"