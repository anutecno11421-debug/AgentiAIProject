Feature: Amazon Search and Product Test
Scenario: Search for iphone and add to cart
Given I am on the Amazon homepage
When I search for 'iphone'
Then I should see search results
When I scroll through the search results
And I filter the results by price above 50000
When I click on an iphone product
Then I should see the product page
When I add the product to cart
Then I should see the cart updated

Scenario: Search with invalid term
Given I am on the Amazon homepage
When I search for an invalid term
Then I should see a no results message

Scenario: Search with empty term
Given I am on the Amazon homepage
When I search with an empty term
Then I should stay on the homepage