# 🤖 Agentic AI Test Platform — Layer 1: AI Agent + Prompt Parser

## Overview

This is **Layer 1** of the Agentic AI Test Platform.
It provides the AI brain that converts natural language prompts into structured, executable test cases.

## Architecture

```
main.py                     ← FastAPI entry point
├── api/
│   ├── routes.py           ← Agent endpoints (/analyze, /generate, /heal, /clarify)
│   └── routes_report.py    ← Report endpoints
├── agent/
│   └── test_generator.py   ← Core AI Agent (Claude-powered)
├── models/
│   └── schemas.py          ← Pydantic request/response models
├── utils/
│   └── file_saver.py       ← Saves .feature / .spec.js / _test.py files
└── output/
    ├── features/           ← BDD .feature files saved here
    └── specs/              ← Playwright/Cypress/Pytest files saved here
```

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Set your API key
cp .env.example .env
# Edit .env → add ANTHROPIC_API_KEY=sk-ant-...

# 3. Run the server
python main.py
# → http://localhost:8000
# → Docs: http://localhost:8000/docs
```

## API Endpoints

### POST `/api/agent/analyze`
Analyze a web application before test generation.
```json
{
  "url": "https://example.com",
  "description": "E-commerce checkout"
}
```

### POST `/api/agent/generate`
Generate test cases from a plain English prompt.
```json
{
  "url": "https://example.com/login",
  "prompt": "Test that a user can log in with valid email and password",
  "test_type": "bdd",
  "save_to_file": true
}
```
Returns structured steps + BDD `.feature` file content, saved to `output/features/`.

### POST `/api/agent/heal`
Self-heal a broken locator during test execution.
```json
{
  "test_id": "test_abc123",
  "step_id": "step_1",
  "failed_locator": "#login-btn",
  "failed_strategy": "css",
  "page_snapshot": "<html>...</html>",
  "element_description": "login button"
}
```

### POST `/api/agent/clarify`
Re-generate with answers to clarifying questions.

### GET `/api/agent/files`
List all generated test files on disk.

## Test Output Examples

### BDD `.feature` file (saved to `output/features/`)
```gherkin
Feature: User Login

  Scenario: Successful login with valid credentials
    Given I am on the login page
    When I enter "user@example.com" in the email field
    And I enter "Password123" in the password field
    And I click the login button
    Then I should be redirected to the dashboard
    And I should see "Welcome back"
```

### Playwright `.spec.js` (saved to `output/specs/`)
```javascript
import { test, expect } from '@playwright/test';

test('User can log in with valid credentials', async ({ page }) => {
  await page.goto('https://example.com/login');
  await page.fill('[name="email"]', 'user@example.com');
  await page.fill('[name="password"]', 'Password123');
  await page.click('#login-button');
  await expect(page).toHaveURL(/dashboard/);
});
```

## Next Layers to Build

| Layer | Description |
|-------|-------------|
| Layer 2 | **Browser Crawler** — Playwright DOM capture + locator harvester |
| Layer 3 | **Self-Healing Engine** — Locator fallback chain + DB storage |
| Layer 4 | **Test Runner** — Executes tests, triggers healing on failure |
| Layer 5 | **Frontend Dashboard** — One-click generate, reports, file browser |
