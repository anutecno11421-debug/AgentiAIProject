# Amazon Search and Cart Test
# URL: https://www.amazon.in
# Generated: 2026-03-16T15:45:06.416772
# Prompt: 1. Search for iphone → results appear2. Filter/scroll to find iphone above price 500003. Click on the product → product page opens  4. Add to cart → cart updates5. Search with invalid term → no results message6. Search empty → stays on homepage

Step 1: [TYPE] search input field
         Value: iphone
         Gherkin: When I search for 'iphone'

Step 2: [ASSERT] search results
         Value: results appear
         Gherkin: Then I see search results

Step 3: [SCROLL] search results
         Gherkin: When I scroll through the search results

Step 4: [FILTER] price filter
         Value: above 50000
         Gherkin: And I filter by price above 50000

Step 5: [CLICK] iphone product
         Gherkin: When I click on an iphone product

Step 6: [ASSERT] product page
         Value: product page opens
         Gherkin: Then I see the product page

Step 7: [CLICK] add to cart button
         Gherkin: When I click the add to cart button

Step 8: [ASSERT] cart
         Value: cart updates
         Gherkin: Then I see the cart updated

Step 9: [TYPE] search input field
         Value: invalid term
         Gherkin: When I search for an invalid term

Step 10: [ASSERT] no results message
         Value: no results message
         Gherkin: Then I see a no results message

Step 11: [TYPE] search input field
         Gherkin: When I search with an empty term

Step 12: [ASSERT] homepage
         Value: stays on homepage
         Gherkin: Then I stay on the homepage
