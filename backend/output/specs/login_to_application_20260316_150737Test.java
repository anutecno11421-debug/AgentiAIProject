# Login to Application
# URL: https://qa.trustonic-alps.com/login
# Generated: 2026-03-16T15:07:37.921764
# Prompt: navigate to the url login to the application
user name:anitha.amala
password:Trustonic@$20
domain:qa_automation

Step 1: [NAVIGATE] login page URL
         Value: https://qa.trustonic-alps.com/login
         Gherkin: Given I am on the login page

Step 2: [TYPE] username input field
         Value: anitha.amala
         Gherkin: When I enter username as 'anitha.amala'

Step 3: [TYPE] password input field
         Value: Trustonic@$20
         Gherkin: And I enter password as 'Trustonic@$20'

Step 4: [TYPE] domain input field
         Value: qa_automation
         Gherkin: And I select domain as 'qa_automation'

Step 5: [CLICK] login button
         Gherkin: And I click on the login button
