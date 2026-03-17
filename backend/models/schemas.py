"""
Data models for the Agentic AI Test Platform
"""
from pydantic import BaseModel, HttpUrl
from typing import Optional, List, Literal
from enum import Enum


class TestType(str, Enum):
    BDD = "bdd"
    PLAYWRIGHT_TS = "playwright_ts"
    PLAYWRIGHT_JS = "playwright_js"
    SELENIUM_JAVA = "selenium_java"
    SELENIUM_PYTHON = "selenium_python"
    ROBOT = "robot"
    # Legacy
    PLAYWRIGHT = "playwright"
    PYTEST = "pytest"
    CYPRESS = "cypress"


class AppType(str, Enum):
    REACT = "react"
    ANGULAR = "angular"
    VUE = "vue"
    PLAIN_HTML = "plain_html"
    UNKNOWN = "unknown"


class LocatorStrategy(str, Enum):
    ID = "id"
    NAME = "name"
    PLACEHOLDER = "placeholder"
    DATA_TESTID = "data-testid"
    ARIA_LABEL = "aria-label"
    CSS = "css"
    XPATH = "xpath"
    TEXT = "text"


# ─── Requests ───────────────────────────────────────────────

class AnalyzeAppRequest(BaseModel):
    url: str
    description: Optional[str] = None  # Optional hint: "e-commerce checkout"

    class Config:
        json_schema_extra = {
            "example": {
                "url": "https://example.com",
                "description": "E-commerce checkout flow"
            }
        }


class GenerateTestRequest(BaseModel):
    url: str
    prompt: str                              # "Test login with valid credentials"
    test_type: TestType = TestType.BDD
    app_context: Optional[dict] = None      # Injected from prior analysis
    save_to_file: bool = True

    class Config:
        json_schema_extra = {
            "example": {
                "url": "https://example.com/login",
                "prompt": "Test that a user can log in with valid email and password",
                "test_type": "bdd",
                "save_to_file": True
            }
        }


class HealLocatorRequest(BaseModel):
    test_id: str
    step_id: str
    failed_locator: str
    failed_strategy: LocatorStrategy
    page_snapshot: str                      # Raw HTML snapshot of live page
    element_description: str               # "login button" — AI uses this to re-find


# ─── Responses ──────────────────────────────────────────────

class LocatorSet(BaseModel):
    element: str                            # "login_button"
    description: str
    primary: Optional[str] = None          # Winning locator (after pass)
    primary_strategy: Optional[LocatorStrategy] = None
    all_locators: dict[str, str] = {}      # strategy → locator string
    healed: bool = False
    collapsed: bool = False                # True once test passed & others archived


class TestStep(BaseModel):
    step_id: str
    action: str                            # "click", "type", "assert", "navigate"
    target: str                            # Element description
    value: Optional[str] = None            # Input value if applicable
    gherkin: Optional[str] = None          # "When I click the login button"
    locator_set: Optional[LocatorSet] = None


class GeneratedTest(BaseModel):
    test_id: str
    title: str
    url: str
    app_type: AppType
    test_type: TestType
    steps: List[TestStep]
    raw_feature: Optional[str] = None     # Full .feature file content
    raw_spec: Optional[str] = None        # Full .spec.js content
    step_definitions: Optional[str] = None  # Step definitions file (BDD)
    file_path: Optional[str] = None       # Where it was saved
    step_defs_path: Optional[str] = None   # Step definitions file path
    prompt_used: str
    clarifications_asked: List[str] = []


class AppAnalysis(BaseModel):
    url: str
    app_type: AppType
    title: Optional[str] = None
    routes: List[str] = []
    components: List[str] = []
    forms: List[dict] = []
    summary: str


class HealResult(BaseModel):
    healed: bool
    new_locator: Optional[str] = None
    new_strategy: Optional[LocatorStrategy] = None
    confidence: float = 0.0
    reason: str
