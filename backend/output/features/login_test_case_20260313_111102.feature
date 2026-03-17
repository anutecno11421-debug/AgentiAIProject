Feature: Login
  Scenario: Successful login
    Given I am on the login page
    When I enter username 'anitha.amala@dragonflytest.com'
    And I enter password 'Testing@123'
    And I click the login button
    Then I should see the dashboard or a success message