# Login to Application
# URL: https://qa.trustonic-alps.com/login
# Generated: 2026-03-16T15:09:07.858860
# Prompt: navigate to the url login to the application
user name:anitha.amala
password:Trustonic@$20
domain:qa_automation

Step 1: [NAVIGATE] URL https://qa.trustonic-alps.com/login
         Gherkin: Given the user navigates to https://qa.trustonic-alps.com/login

Step 2: [TYPE] username input field
         Value: anitha.amala
         Gherkin: When the user enters username as anitha.amala

Step 3: [TYPE] password input field
         Value: Trustonic@$20
         Gherkin: And the user enters password as Trustonic@$20

Step 4: [TYPE] domain input field
         Value: qa_automation
         Gherkin: And the user selects domain as qa_automation

Step 5: [CLICK] login button
         Gherkin: And the user clicks on the login button
