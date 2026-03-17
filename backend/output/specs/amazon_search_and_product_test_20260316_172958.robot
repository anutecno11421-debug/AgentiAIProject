# Amazon Search and Product Test
# URL: https://www.amazon.in
# Generated: 2026-03-16T17:29:58.628815
# Prompt: 1. Search for iphone → results appear
2. Filter/scroll to find iphone above price 50000
3. Click on the product → product page opens  
4. Add to cart → cart updates
5. Search with invalid term → no results message
6. Search empty → stays on homepage

Step 1: [TYPE] search input field
         Value: iphone
         Gherkin: When user searches for 'iphone'

Step 2: [ASSERT] search results
         Value: results appear
         Gherkin: Then search results appear

Step 3: [SCROLL] search results
         Gherkin: When user scrolls through search results

Step 4: [FILTER] price filter
         Value: above 50000
         Gherkin: And filters by price above 50000

Step 5: [CLICK] iphone product
         Gherkin: When user clicks on an iphone product

Step 6: [ASSERT] product page
         Value: product page opens
         Gherkin: Then product page opens

Step 7: [CLICK] add to cart button
         Gherkin: When user clicks add to cart

Step 8: [ASSERT] cart
         Value: cart updates
         Gherkin: Then cart updates

Step 9: [TYPE] search input field
         Value: invalid term
         Gherkin: When user searches for an invalid term

Step 10: [ASSERT] no results message
         Value: no results message appears
         Gherkin: Then no results message appears

Step 11: [TYPE] search input field
         Gherkin: When user searches with an empty term

Step 12: [ASSERT] homepage
         Value: stays on homepage
         Gherkin: Then stays on homepage
