Feature: Login
  Scenario: Successful login
    Given I am on the login page
    When I enter the username 'prathyusha.bandi@dragonflytest.com'
    And I enter the password 'Saiprathyusha@123'
    And I click on the login button
    # Then clause is missing due to lack of information about expected outcome