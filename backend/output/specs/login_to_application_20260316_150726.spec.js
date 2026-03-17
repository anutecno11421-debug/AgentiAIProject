const { test, expect } = require('@playwright/test');

test('login to application', async ({ page }) => {
  await page.goto('https://qa.trustonic-alps.com/login');
  await page.fill('input[name="username"]', 'anitha.amala');
  await page.fill('input[name="password"]', 'Trustonic@$20');
  await page.fill('input[name="domain"]', 'qa_automation');
  await page.click('button[type="submit"]');
});