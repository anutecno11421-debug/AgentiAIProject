Feature: Search for 5g mobile under 8000 on Amazon
Scenario: Search for 5g mobile under 8000
Given I am on the Amazon homepage
When I enter '5g mobile under 8000' in the search field
And I click the search button
Then the search results page is loaded
And at least one product is displayed in the search results