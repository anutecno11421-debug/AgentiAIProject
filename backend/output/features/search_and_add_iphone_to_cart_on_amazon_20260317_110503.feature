Feature: Search and Add iPhone to Cart on Amazon
Scenario: Search for iPhone and add to cart
Given I am on the amazon.in website
When I enter 'iphone' in the search field
And I click the search button
Then I check if the first product price is above 100000
And I click the first product if the price is above 100000
And I scroll down the page 3 times if the price is not above 100000
Then I check the prices of the products on the page
And I click the next page button if the product is not found
And I click the product when it is found
And I add the product to cart