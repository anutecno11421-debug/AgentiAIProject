Feature: Amazon Search Test

Scenario: Search for 5g mobile under 8000

Given the Amazon homepage is open
When I type "5g mobile under 8000" in the search field
And I click the search button
Then the search results page is loaded
And at least one product is displayed