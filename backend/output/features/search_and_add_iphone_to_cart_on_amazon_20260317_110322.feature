Feature: Search and Add iPhone to Cart on Amazon

Scenario: Search for iPhone and add to cart
Given I am on the Amazon homepage
When I search for 'iphone'
And I click the search button
Then I check if the first product price is above 100000
And I click the first product if its price is above 100000
And I scroll down the page 3 times if the first product price is not above 100000
Then I check the prices of the products on the page
And I click the next page button if no product with price above 100000 is found
And I click the product with price above 100000 when found
And I add the product to cart