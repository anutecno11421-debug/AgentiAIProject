# Login to Application
# URL: https://qa.trustonic-alps.com/login
# Generated: 2026-03-16T15:08:48.154051
# Prompt: navigate to the url login to the application
user name:anitha.amala
password:Trustonic@$20
domain:qa_automation

Step 1: [NAVIGATE] login page URL
         Value: https://qa.trustonic-alps.com/login
         Gherkin: Given the user navigates to the login page

Step 2: [TYPE] username input field
         Value: anitha.amala
         Gherkin: When the user enters the username 'anitha.amala'

Step 3: [TYPE] password input field
         Value: Trustonic@$20
         Gherkin: And the user enters the password 'Trustonic@$20'

Step 4: [TYPE] domain input field
         Value: qa_automation
         Gherkin: And the user selects the domain 'qa_automation'

Step 5: [CLICK] login button
         Gherkin: And the user clicks the login button

Step 6: [ASSERT] login success message or page title
         Gherkin: Then the user should be logged in successfully
