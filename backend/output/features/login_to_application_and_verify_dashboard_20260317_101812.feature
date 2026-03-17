Feature: Login to Application and Verify Dashboard
Scenario: Successful login and redirection to dashboard
Given I navigate to the login page
When I enter the username as "anitha.amala"
And I enter the password as "Trustonic@$20"
And I select the domain as "qa_automation"
And I click the login button
Then I should be redirected to the dashboard page
And the page title should contain "Dashboard"