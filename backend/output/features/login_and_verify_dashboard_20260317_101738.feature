Feature: Login and Verify Dashboard
  Scenario: Successful login and redirect to dashboard
    Given I navigate to the url "https://qa.trustonic-alps.com/login"
    When I enter "anitha.amala" in the username field
    And I enter "Trustonic@$20" in the password field
    And I enter "qa_automation" in the domain field
    And I click the login button
    Then the page title should contain "Dashboard"
    And the current URL should be the dashboard page URL