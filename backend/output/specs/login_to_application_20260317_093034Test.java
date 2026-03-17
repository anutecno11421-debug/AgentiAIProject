# Login to Application
# URL: https://qa.trustonic-alps.com/login
# Generated: 2026-03-17T09:30:34.306006
# Prompt: navigate to the url login to the application
user name:anitha.amala
password:Trustonic@$20
domain:qa_automation

Step 1: [NAVIGATE] URL
         Value: https://qa.trustonic-alps.com/login
         Gherkin: Given I navigate to the login page

Step 2: [TYPE] username input field
         Value: anitha.amala
         Gherkin: When I enter the username 'anitha.amala'

Step 3: [TYPE] password input field
         Value: Trustonic@$20
         Gherkin: And I enter the password 'Trustonic@$20'

Step 4: [TYPE] domain input field
         Value: qa_automation
         Gherkin: And I select the domain 'qa_automation'

Step 5: [CLICK] login button
         Gherkin: And I click the login button

Step 6: [ASSERT] login success message
         Gherkin: Then I should see a successful login message
