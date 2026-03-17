# Navigate to URL and Search for Oops Concepts in Videos
# URL: https://rameshsoft.com
# Generated: 2026-03-16T17:53:44.403269
# Prompt: navigate to the url and click on the videos,in the search enter the oops concepts

Step 1: [NAVIGATE] https://rameshsoft.com
         Gherkin: Given I am on the homepage

Step 2: [CLICK] videos link
         Gherkin: When I click on the videos link

Step 3: [TYPE] search input field
         Value: oops concepts
         Gherkin: And I enter 'oops concepts' in the search field

Step 4: [CLICK] search button
         Gherkin: And I click the search button

Step 5: [ASSERT] search results
         Value: oops concepts
         Gherkin: Then I should see search results containing 'oops concepts'
