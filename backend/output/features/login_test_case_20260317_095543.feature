Feature: Login
  Scenario: Successful login
    Given I am on the login page
    When I enter the username 'anitha.amala@dragonflytest.com'
    And I enter the password 'Testing@12345'
    And I click the login button
    Then I should see the dashboard or a success message