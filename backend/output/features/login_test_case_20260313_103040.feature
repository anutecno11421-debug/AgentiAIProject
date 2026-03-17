Feature: Login
Scenario: Successful login
Given I am on the login page
When I enter "anitha.amala" into the username field
And I enter "Trustonic@$20" into the password field
And I click the login button
Then I should see a login success message

Scenario: Invalid username
Given I am on the login page
When I enter "invalid" into the username field
And I enter "Trustonic@$20" into the password field
And I click the login button
Then I should see an error message

Scenario: Invalid password
Given I am on the login page
When I enter "anitha.amala" into the username field
And I enter "invalid" into the password field
And I click the login button
Then I should see an error message