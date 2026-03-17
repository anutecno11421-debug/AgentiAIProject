"""
File Persistence Utility
Saves generated test cases to disk:
  - BDD        → output/features/*.feature
  - Playwright → output/specs/*.spec.js
  - Pytest     → output/specs/*_test.py
  - Cypress    → output/specs/*.cy.js
  - Steps JSON → output/steps/*.steps.json   (always saved)
  - Index      → output/index.json           (master list)
"""
import json
import re
from pathlib import Path
from datetime import datetime

from models.schemas import GeneratedTest, TestType

BASE_OUTPUT_DIR = Path("output")
FEATURES_DIR    = BASE_OUTPUT_DIR / "features"
SPECS_DIR       = BASE_OUTPUT_DIR / "specs"
STEPS_DIR       = BASE_OUTPUT_DIR / "steps"
INDEX_FILE      = BASE_OUTPUT_DIR / "index.json"


def ensure_dirs():
    FEATURES_DIR.mkdir(parents=True, exist_ok=True)
    SPECS_DIR.mkdir(parents=True, exist_ok=True)
    STEPS_DIR.mkdir(parents=True, exist_ok=True)


def safe_filename(title: str) -> str:
    return re.sub(r"[^a-z0-9_]", "_", title.lower().strip())[:60]


# ─── Save steps as structured JSON ───────────────────────────────────────────

def save_steps_json(test: GeneratedTest, base_name: str) -> str:
    """Always save a human-readable steps JSON file."""
    steps_data = {
        "test_id":    test.test_id,
        "title":      test.title,
        "url":        test.url,
        "prompt":     test.prompt_used,
        "test_type":  test.test_type.value,
        "app_type":   test.app_type.value,
        "generated":  datetime.now().isoformat(),
        "total_steps": len(test.steps),
        "steps": [
            {
                "step_number": i + 1,
                "step_id":     s.step_id,
                "action":      s.action,
                "target":      s.target,
                "value":       s.value,
                "gherkin":     s.gherkin,
                "locator_element": (s.locator_set.element if s.locator_set else None),
            }
            for i, s in enumerate(test.steps)
        ],
        "clarifications": test.clarifications_asked,
    }
    path = STEPS_DIR / f"{base_name}.steps.json"
    path.write_text(json.dumps(steps_data, indent=2), encoding="utf-8")
    return str(path)


# ─── Update master index ──────────────────────────────────────────────────────

def update_index(entry: dict):
    """Append entry to the master output/index.json."""
    index = []
    if INDEX_FILE.exists():
        try:
            index = json.loads(INDEX_FILE.read_text(encoding="utf-8"))
        except Exception:
            index = []
    index.insert(0, entry)          # newest first
    INDEX_FILE.write_text(json.dumps(index, indent=2), encoding="utf-8")


# ─── Main save function ───────────────────────────────────────────────────────

def save_test(test: GeneratedTest) -> str:
    """
    Persist a GeneratedTest to disk.
    Always saves: steps JSON + test file (feature/spec/txt).
    Returns the saved test file path.
    """
    ensure_dirs()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    base_name = f"{safe_filename(test.title)}_{timestamp}"

    # 1. Always save steps JSON
    steps_path = save_steps_json(test, base_name)

    # 2. Save the test file in its format
    step_defs_path = None
    if test.test_type == TestType.BDD:
        # Save feature file (raw or auto-built)
        feature_content = test.raw_feature or _build_feature_file(test)
        file_path = FEATURES_DIR / f"{base_name}.feature"
        file_path.write_text(feature_content, encoding="utf-8")
        # Always save step definitions
        step_defs_content = test.step_definitions or _build_step_definitions(test)
        step_defs_path = SPECS_DIR / f"{base_name}_steps.py"
        step_defs_path.write_text(step_defs_content, encoding="utf-8")
        # Set directly on test object so API can return it
        test.step_defs_path = str(step_defs_path)
        print(f"[FileSaver] ✓ Step defs saved: {step_defs_path}")

    elif test.test_type == TestType.PLAYWRIGHT_TS:
        content_to_write = test.raw_spec or _build_plain_text(test)
        file_path = SPECS_DIR / f"{base_name}.spec.ts"
        file_path.write_text(content_to_write, encoding="utf-8")
        step_defs_path = SPECS_DIR / f"{base_name}_steps.py"
        step_defs_path.write_text(_build_step_definitions(test), encoding="utf-8")
        test.step_defs_path = str(step_defs_path)

    elif test.test_type in (TestType.PLAYWRIGHT_JS, TestType.PLAYWRIGHT):
        content_to_write = test.raw_spec or _build_plain_text(test)
        file_path = SPECS_DIR / f"{base_name}.spec.js"
        file_path.write_text(content_to_write, encoding="utf-8")
        step_defs_path = SPECS_DIR / f"{base_name}_steps.py"
        step_defs_path.write_text(_build_step_definitions(test), encoding="utf-8")
        test.step_defs_path = str(step_defs_path)

    elif test.test_type == TestType.SELENIUM_JAVA:
        content_to_write = test.raw_spec or _build_plain_text(test)
        file_path = SPECS_DIR / f"{base_name}Test.java"
        file_path.write_text(content_to_write, encoding="utf-8")
        step_defs_path = SPECS_DIR / f"{base_name}_steps.java"
        step_defs_path.write_text(_build_step_definitions_java(test), encoding="utf-8")
        test.step_defs_path = str(step_defs_path)

    elif test.test_type == TestType.SELENIUM_PYTHON:
        content_to_write = test.raw_spec or _build_plain_text(test)
        file_path = SPECS_DIR / f"{base_name}_test.py"
        file_path.write_text(content_to_write, encoding="utf-8")
        step_defs_path = SPECS_DIR / f"{base_name}_steps.py"
        step_defs_path.write_text(_build_step_definitions(test), encoding="utf-8")
        test.step_defs_path = str(step_defs_path)

    elif test.test_type == TestType.ROBOT:
        content_to_write = test.raw_spec or _build_plain_text(test)
        file_path = SPECS_DIR / f"{base_name}.robot"
        file_path.write_text(content_to_write, encoding="utf-8")
        step_defs_path = SPECS_DIR / f"{base_name}_keywords.robot"
        step_defs_path.write_text(_build_robot_keywords(test), encoding="utf-8")
        test.step_defs_path = str(step_defs_path)

    elif test.test_type == TestType.PYTEST:
        content_to_write = test.raw_spec or _build_plain_text(test)
        file_path = SPECS_DIR / f"{base_name}_test.py"
        file_path.write_text(content_to_write, encoding="utf-8")
        step_defs_path = SPECS_DIR / f"{base_name}_steps.py"
        step_defs_path.write_text(_build_step_definitions(test), encoding="utf-8")
        test.step_defs_path = str(step_defs_path)

    elif test.test_type == TestType.CYPRESS:
        content_to_write = test.raw_spec or _build_plain_text(test)
        file_path = SPECS_DIR / f"{base_name}.cy.js"
        file_path.write_text(content_to_write, encoding="utf-8")
        step_defs_path = SPECS_DIR / f"{base_name}_steps.js"
        step_defs_path.write_text(_build_step_definitions_js(test), encoding="utf-8")
        test.step_defs_path = str(step_defs_path)

    else:
        file_path = BASE_OUTPUT_DIR / f"{base_name}.txt"
        file_path.write_text(_build_plain_text(test), encoding="utf-8")
        step_defs_path = BASE_OUTPUT_DIR / f"{base_name}_steps.py"
        step_defs_path.write_text(_build_step_definitions(test), encoding="utf-8")
        test.step_defs_path = str(step_defs_path)

    # 3. Update master index
    update_index({
        "test_id":    test.test_id,
        "title":      test.title,
        "url":        test.url,
        "prompt":     test.prompt_used,
        "test_type":  test.test_type.value,
        "total_steps": len(test.steps),
        "generated":  datetime.now().isoformat(),
        "test_file":  str(file_path),
        "steps_file": steps_path,
        "step_defs_file": str(step_defs_path) if step_defs_path else None,
    })

    # Also set step_defs_path directly on the test object so caller can use it
    if step_defs_path:
        test.step_defs_path = str(step_defs_path)

    return str(file_path)


def _build_plain_text(test: GeneratedTest) -> str:
    lines = [
        f"# {test.title}",
        f"# URL: {test.url}",
        f"# Generated: {datetime.now().isoformat()}",
        f"# Prompt: {test.prompt_used}",
        "",
    ]
    for i, step in enumerate(test.steps):
        lines.append(f"Step {i+1}: [{step.action.upper()}] {step.target}")
        if step.value:
            lines.append(f"         Value: {step.value}")
        if step.gherkin:
            lines.append(f"         Gherkin: {step.gherkin}")
        lines.append("")
    return "\n".join(lines)


# ─── Read helpers ─────────────────────────────────────────────────────────────

def read_file(file_path: str) -> str:
    """Read any saved file and return its content."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")
    return path.read_text(encoding="utf-8")


def get_index() -> list[dict]:
    """Return the master index of all generated tests."""
    if INDEX_FILE.exists():
        try:
            return json.loads(INDEX_FILE.read_text(encoding="utf-8"))
        except Exception:
            return []
    return []


def list_saved_tests() -> list[dict]:
    """Return metadata of all saved test files."""
    ensure_dirs()
    files = []
    for path in sorted(BASE_OUTPUT_DIR.rglob("*"), reverse=True):
        if path.is_file() and path.name != "index.json":
            files.append({
                "path":       str(path),
                "name":       path.name,
                "type":       path.suffix,
                "folder":     path.parent.name,
                "size_bytes": path.stat().st_size,
                "modified":   datetime.fromtimestamp(path.stat().st_mtime).isoformat(),
            })
    return files


def _build_step_definitions(test) -> str:
    """
    Auto-generate a pytest-bdd step definitions file from the test steps.
    Used as fallback when the AI doesn't return step_definitions.
    """
    lines = [
        "import pytest",
        "from pytest_bdd import given, when, then, parsers",
        "from playwright.sync_api import Page, expect",
        "",
        "",
        f'# Step Definitions for: {test.title}',
        f'# URL: {test.url}',
        f'# Auto-generated — {__import__("datetime").datetime.now().strftime("%Y-%m-%d %H:%M")}',
        "",
        "",
        "@pytest.fixture",
        "def browser_page(playwright):",
        "    browser = playwright.chromium.launch(headless=False)",
        "    page = browser.new_page()",
        f'    page.goto("{test.url}")',
        "    yield page",
        "    browser.close()",
        "",
        "",
    ]

    seen = set()
    for step in test.steps:
        gherkin = step.gherkin or ""
        action  = (step.action or "").lower()
        target  = step.target or ""
        value   = step.value or ""

        # Determine decorator
        gherkin_lower = gherkin.lower()
        if gherkin_lower.startswith("given"):
            decorator = "given"
        elif gherkin_lower.startswith("when"):
            decorator = "when"
        elif gherkin_lower.startswith("then"):
            decorator = "then"
        else:
            decorator = "when"

        # Clean the gherkin line for the pattern
        pattern = re.sub(r'^(given|when|then|and|but)\s+', '', gherkin, flags=re.IGNORECASE).strip()
        if not pattern:
            pattern = f"{action} {target}".strip()

        # Avoid duplicate step defs
        if pattern in seen:
            continue
        seen.add(pattern)

        # Build function name
        func_name = re.sub(r'[^a-z0-9]', '_', pattern.lower())[:60].strip('_')

        lines.append(f'@{decorator}(parsers.parse("{pattern}"))')
        lines.append(f"def {func_name}(browser_page):")

        # Body based on action type
        if action == "navigate":
            lines.append(f'    browser_page.goto("{value or test.url}")')
        elif action in ("type", "fill", "input"):
            lines.append(f'    browser_page.get_by_label("{target}").fill("{value}")')
            lines.append(f'    # Alternatively: browser_page.get_by_placeholder("{target}").fill("{value}")')
        elif action == "click":
            lines.append(f'    browser_page.get_by_role("button", name="{target}").click()')
            lines.append(f'    # Alternatively: browser_page.get_by_text("{target}").click()')
        elif action in ("assert", "assert_visible", "verify"):
            lines.append(f'    expect(browser_page.get_by_text("{target}")).to_be_visible()')
        elif action == "assert_url":
            lines.append(f'    expect(browser_page).to_have_url("{value}")')
        elif action == "hover":
            lines.append(f'    browser_page.get_by_text("{target}").hover()')
        elif action == "select":
            lines.append(f'    browser_page.get_by_label("{target}").select_option("{value}")')
        elif action == "wait":
            ms = int(value) if str(value).isdigit() else 1000
            lines.append(f'    browser_page.wait_for_timeout({ms})')
        elif action == "scroll":
            lines.append(f'    browser_page.get_by_text("{target}").scroll_into_view_if_needed()')
        else:
            lines.append(f'    pass  # TODO: implement {action} on {target}')

        lines.append("")
        lines.append("")

    return "\n".join(lines)


def _build_feature_file(test) -> str:
    """Auto-build a .feature file from structured steps when raw_feature is missing."""
    lines = [
        f"Feature: {test.title}",
        f"  # URL: {test.url}",
        f"  # Auto-generated",
        "",
        f"  Scenario: {test.title}",
    ]
    for step in test.steps:
        gherkin = step.gherkin or ""
        if not gherkin:
            action = (step.action or "").lower()
            target = step.target or ""
            value  = step.value or ""
            if action == "navigate":
                gherkin = f"Given I navigate to {value or test.url}"
            elif action in ("type", "fill", "input"):
                gherkin = f"When I enter \"{value}\" in the {target} field"
            elif action == "click":
                gherkin = f"When I click the {target}"
            elif action in ("assert", "assert_visible"):
                gherkin = f"Then I should see the {target}"
            else:
                gherkin = f"When I {action} {target}"
        lines.append(f"    {gherkin}")
    return "\n".join(lines)


def _build_step_definitions_java(test) -> str:
    """Generate Selenium + JUnit5 step definitions in Java."""
    lines = [
        "import org.junit.jupiter.api.*;",
        "import org.openqa.selenium.*;",
        "import org.openqa.selenium.chrome.ChromeDriver;",
        "import org.openqa.selenium.support.ui.*;",
        "import java.time.Duration;",
        "",
        f"// Step Definitions for: {test.title}",
        f"// URL: {test.url}",
        "",
        "public class StepDefinitions {",
        "    WebDriver driver;",
        "",
        "    @BeforeEach",
        "    void setUp() {",
        "        driver = new ChromeDriver();",
        "        driver.manage().timeouts().implicitlyWait(Duration.ofSeconds(10));",
        f'        driver.get("{test.url}");',
        "    }",
        "",
        "    @AfterEach",
        "    void tearDown() { driver.quit(); }",
        "",
    ]
    for step in test.steps:
        action = (step.action or "").lower()
        target = step.target or ""
        value  = step.value or ""
        func   = re.sub(r'[^a-zA-Z0-9]', '_', target)[:40].strip('_') or "step"
        lines.append(f"    @Test")
        lines.append(f"    void {func}() {{")
        if action == "navigate":
            lines.append(f'        driver.get("{value or test.url}");')
        elif action in ("type", "fill", "input"):
            lines.append(f'        driver.findElement(By.name("{target}")).sendKeys("{value}");')
        elif action == "click":
            lines.append(f'        driver.findElement(By.xpath("//*[contains(text(),\\"{target}\\")]")).click();')
        elif action in ("assert", "assert_visible"):
            lines.append(f'        Assertions.assertTrue(driver.findElement(By.xpath("//*[contains(text(),\\"{target}\\")]")).isDisplayed());')
        else:
            lines.append(f'        // TODO: {action} on {target}')
        lines.append("    }")
        lines.append("")
    lines.append("}")
    return "\n".join(lines)


def _build_robot_keywords(test) -> str:
    """Generate Robot Framework keywords file."""
    lines = [
        "*** Settings ***",
        "Library    SeleniumLibrary",
        "",
        "*** Variables ***",
        f"${{URL}}    {test.url}",
        f"${{BROWSER}}    chrome",
        "",
        "*** Keywords ***",
        "",
        "Open Browser To Login Page",
        "    Open Browser    ${{URL}}    ${{BROWSER}}",
        "    Maximize Browser Window",
        "",
    ]
    for step in test.steps:
        action = (step.action or "").lower()
        target = step.target or ""
        value  = step.value or ""
        kw_name = target.title()
        lines.append(kw_name)
        if action == "navigate":
            lines.append(f"    Go To    {value or test.url}")
        elif action in ("type", "fill", "input"):
            lines.append(f"    Input Text    xpath=//*[@placeholder='{target}' or @name='{target}']    {value}")
        elif action == "click":
            lines.append(f"    Click Element    xpath=//*[contains(text(),'{target}')]")
        elif action in ("assert", "assert_visible"):
            lines.append(f"    Element Should Be Visible    xpath=//*[contains(text(),'{target}')]")
        else:
            lines.append(f"    Log    {action} on {target}")
        lines.append("")
    lines += [
        "*** Test Cases ***",
        "",
        f"{test.title}",
        "    Open Browser To Login Page",
    ]
    for step in test.steps:
        lines.append(f"    {(step.target or '').title()}")
    lines.append("    Close Browser")
    return "\n".join(lines)


def _build_step_definitions_js(test) -> str:
    """Generate Cypress step definitions in JS."""
    lines = [
        f"// Step Definitions for: {test.title}",
        f"// URL: {test.url}",
        "",
        'import { Given, When, Then } from "@badeball/cypress-cucumber-preprocessor";',
        "",
    ]
    for step in test.steps:
        action  = (step.action or "").lower()
        target  = step.target or ""
        value   = step.value or ""
        pattern = target.replace('"', '\\"')
        func    = re.sub(r'[^a-z0-9]', '_', target.lower())[:40].strip('_')
        lines.append(f'When("{pattern}", () => {{')
        if action in ("type", "fill", "input"):
            lines.append(f'    cy.get(\'[placeholder*="{target}"],[name*="{target}"]\').type("{value}");')
        elif action == "click":
            lines.append(f'    cy.contains("{target}").click();')
        elif action in ("assert", "assert_visible"):
            lines.append(f'    cy.contains("{target}").should("be.visible");')
        elif action == "navigate":
            lines.append(f'    cy.visit("{value or test.url}");')
        else:
            lines.append(f'    // TODO: {action} on {target}')
        lines.append("});")
        lines.append("")
    return "\n".join(lines)
