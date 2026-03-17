Feature: Login
Scenario: Successful login
Given I enter "prathyusha.bandi@dragonflytest.com" in the username field
And I enter "Saiprathyusha@123" in the password field
When I click the login button
Then I should see the dashboard