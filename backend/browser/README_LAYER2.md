# Layer 2: Browser Crawler + Locator Harvester

## New Files in This Layer

```
browser/
├── __init__.py
├── crawler.py            ← Opens real browser, detects app type, maps routes/forms
├── harvester.py          ← Extracts ALL locators for every interactive element
└── snapshot_manager.py   ← Saves/diffs DOM snapshots for self-healing

api/
└── routes_browser.py     ← 6 new FastAPI endpoints
```

## New API Endpoints (prefix: /api/browser)

| Method | Path                  | What it does |
|--------|-----------------------|--------------|
| POST   | `/crawl`              | Open URL in real browser, detect app type, routes, forms |
| POST   | `/harvest`            | Harvest all locators from every interactable element |
| POST   | `/snapshot`           | Capture + save full DOM snapshot + screenshot |
| POST   | `/diff`               | Detect UI changes vs last saved snapshot |
| GET    | `/snapshots`          | List all saved snapshots |
| POST   | `/crawl-and-harvest`  | Full pipeline in one call (crawl + harvest) |

## Locator Priority Chain

For every element found, locators are collected and ranked:

```
1. id              → #submit-btn               (highest confidence)
2. data-testid     → [data-testid="submit"]
3. name            → [name="submit"]
4. placeholder     → [placeholder="Enter email"]
5. aria-label      → [aria-label="Submit form"]
6. css             → form.login > button:nth-of-type(1)
7. xpath           → /html/body/main/form/button[1]
8. text            → "Submit"                  (lowest confidence)
```

## Example: Harvest Response

```json
{
  "url": "https://example.com/login",
  "element_count": 12,
  "locator_map": {
    "email_input": {
      "description": "email input",
      "tag": "input",
      "type": "email",
      "visible": true,
      "locators": {
        "id": "#email",
        "name": "[name=\"email\"]",
        "placeholder": "[placeholder=\"Enter your email\"]",
        "css": "form.login-form > input:nth-of-type(1)",
        "xpath": "/html/body/main/form/input[1]"
      },
      "primary": "#email",
      "primary_strategy": "id",
      "healed": false,
      "collapsed": false
    }
  }
}
```

## First-Time Setup

```bash
# Install Playwright browsers (one-time)
playwright install chromium
playwright install-deps chromium

# Run the server
python main.py
```

## How It Connects to Layer 3 (Self-Healing)

1. `/crawl-and-harvest` is called at test start → full locator map stored
2. During execution, locator used from `primary` field
3. If locator fails → Layer 3 self-healing reads all locators in fallback order
4. UI change detected? → `/diff` detects it → `/harvest` re-runs automatically
5. After test passes → all non-primary locators marked `collapsed: true`
