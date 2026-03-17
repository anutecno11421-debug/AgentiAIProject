Feature: Login
  Scenario: Successful login
    Given I am on the login page
    When I enter 'anitha.amala@dragonflytest.com' in the email field
    And I enter 'Testing@123' in the password field
    And I click the login button
    Then I should see the dashboard or a success message