Feature: Login Test
Scenario: Successful login
Given I navigate to the login url
When I enter username 'anitha.amala'
And I enter password 'Trustonic@$20'
And I click the login button
Then I should be redirected to the dashboard page

Scenario: Invalid login
Given I navigate to the login url
When I enter username 'anitha.amala'
And I enter password 'wrongpassword'
And I click the login button
Then I should see an error message 'Invalid username or password'