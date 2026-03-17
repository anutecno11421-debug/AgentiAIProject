*** Settings ***
Library    SeleniumLibrary

*** Variables ***
${URL}    https://qa.trustonic-alps.com/login
${BROWSER}    chrome

*** Keywords ***

Open Browser To Login Page
    Open Browser    ${{URL}}    ${{BROWSER}}
    Maximize Browser Window

Url Https://Qa.Trustonic-Alps.Com/Login
    Go To    https://qa.trustonic-alps.com/login

Username Input Field
    Input Text    xpath=//*[@placeholder='username input field' or @name='username input field']    anitha.amala

Password Input Field
    Input Text    xpath=//*[@placeholder='password input field' or @name='password input field']    Trustonic@$20

Domain Input Field
    Input Text    xpath=//*[@placeholder='domain input field' or @name='domain input field']    qa_automation

Login Button
    Click Element    xpath=//*[contains(text(),'login button')]

*** Test Cases ***

Login to Application
    Open Browser To Login Page
    Url Https://Qa.Trustonic-Alps.Com/Login
    Username Input Field
    Password Input Field
    Domain Input Field
    Login Button
    Close Browser