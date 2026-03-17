Feature: Search and Add iPhone to Cart on Amazon
Scenario: Search for iPhone and add to cart
Given I am on the Amazon India website
When I search for 'iPhone'
And I click the search button
Then I check if the price of the first product is above 100000
And I click the first product if its price is above 100000
And I scroll down the page 3 times if the price is not above 100000
Then I check the prices of the products on the page
And I click the next page button if the iPhone is not found
And I click the iPhone product when it is found
And I add the iPhone to cart