Feature: Login
Scenario: Successful login
Given I am on the login page
When I enter username 'anitha.amala'
And I enter password 'Trustonic@$20'
And I click on the login button
Then I should see a successful login message

Scenario: Invalid username
Given I am on the login page
When I enter username 'invalid'
And I enter password 'Trustonic@$20'
And I click on the login button
Then I should see an error message

Scenario: Invalid password
Given I am on the login page
When I enter username 'anitha.amala'
And I enter password 'invalid'
And I click on the login button
Then I should see an error message