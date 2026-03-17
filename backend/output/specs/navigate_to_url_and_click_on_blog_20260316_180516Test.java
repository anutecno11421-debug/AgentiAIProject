# Navigate to URL and Click on Blog
# URL: https://rameshsoft.com
# Generated: 2026-03-16T18:05:16.113411
# Prompt: navigate to the url and click on blog

Step 1: [NAVIGATE] https://rameshsoft.com
         Gherkin: Given I am on the homepage

Step 2: [CLICK] Blog link
         Gherkin: When I click on the blog link

Step 3: [ASSERT] Blog page title
         Value: Blog
         Gherkin: Then I should see the blog page
