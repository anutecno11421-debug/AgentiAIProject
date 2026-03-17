Feature: Login Test
Scenario: Successful Login
Given I am on the login page
When I enter my username as 'prathyusha.bandi@dragonflytest.com'
And I enter my password as 'Testing@123'
And I click on the login button
Then I should see the dashboard or a success message