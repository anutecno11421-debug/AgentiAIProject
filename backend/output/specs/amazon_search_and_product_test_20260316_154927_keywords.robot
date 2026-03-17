*** Settings ***
Library    SeleniumLibrary

*** Variables ***
${URL}    https://www.amazon.in
${BROWSER}    chrome

*** Keywords ***

Open Browser To Login Page
    Open Browser    ${{URL}}    ${{BROWSER}}
    Maximize Browser Window

Search Input Field
    Input Text    xpath=//*[@placeholder='search input field' or @name='search input field']    iphone

Search Results
    Element Should Be Visible    xpath=//*[contains(text(),'search results')]

Search Results
    Log    scroll on search results

Product Price
    Element Should Be Visible    xpath=//*[contains(text(),'product price')]

Product Link
    Click Element    xpath=//*[contains(text(),'product link')]

Product Page
    Element Should Be Visible    xpath=//*[contains(text(),'product page')]

Add To Cart Button
    Click Element    xpath=//*[contains(text(),'add to cart button')]

Cart
    Element Should Be Visible    xpath=//*[contains(text(),'cart')]

Search Input Field
    Input Text    xpath=//*[@placeholder='search input field' or @name='search input field']    invalid term

No Results Message
    Element Should Be Visible    xpath=//*[contains(text(),'no results message')]

Search Input Field
    Input Text    xpath=//*[@placeholder='search input field' or @name='search input field']    

Homepage
    Element Should Be Visible    xpath=//*[contains(text(),'homepage')]

*** Test Cases ***

Amazon Search and Product Test
    Open Browser To Login Page
    Search Input Field
    Search Results
    Search Results
    Product Price
    Product Link
    Product Page
    Add To Cart Button
    Cart
    Search Input Field
    No Results Message
    Search Input Field
    Homepage
    Close Browser