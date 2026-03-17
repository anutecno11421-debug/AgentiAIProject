# Amazon Search and Filter Test
# URL: https://www.amazon.in
# Generated: 2026-03-16T15:48:14.824733
# Prompt: 1. Search for iphone → results appear
2. Filter/scroll to find iphone above price 50000
3. Click on the product → product page opens  
4. Add to cart → cart updates
5. Search with invalid term → no results message
6. Search empty → stays on homepage

Step 1: [TYPE] search input field
         Value: iphone
         Gherkin: When I search for 'iphone'

Step 2: [ASSERT] search results
         Value: results appear
         Gherkin: Then I should see search results

Step 3: [CLICK] filter by price above 50000
         Gherkin: When I filter by price above 50000

Step 4: [SCROLL] results list
         Gherkin: And I scroll through the results

Step 5: [CLICK] first iphone product above 50000
         Gherkin: When I click on the first iphone product above 50000

Step 6: [ASSERT] product page
         Value: product page opens
         Gherkin: Then I should see the product page

Step 7: [CLICK] add to cart button
         Gherkin: When I click the add to cart button

Step 8: [ASSERT] cart
         Value: cart updates
         Gherkin: Then I should see the cart updated

Step 9: [TYPE] search input field
         Value: invalid term
         Gherkin: When I search for 'invalid term'

Step 10: [ASSERT] no results message
         Value: no results message
         Gherkin: Then I should see a no results message

Step 11: [TYPE] search input field
         Gherkin: When I search for an empty term

Step 12: [ASSERT] homepage
         Value: stays on homepage
         Gherkin: Then I should still be on the homepage
