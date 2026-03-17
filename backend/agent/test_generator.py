"""
Core AI Agent - Prompt Parser & Test Case Generator
Uses Groq (free tier) with Llama 3.3 70B
"""
import json
import re
import uuid
import os
from typing import Optional
from groq import Groq

from models.schemas import (
    GenerateTestRequest, GeneratedTest, TestStep, LocatorSet,
    AppType, TestType, LocatorStrategy
)

# ─── System Prompts ──────────────────────────────────────────────────────────

SYSTEM_PROMPT_PARSER = """
You are an expert QA automation agent. Your job is to:
1. Understand a natural language test description
2. Break it into precise, ordered test steps
3. Identify every UI element involved
4. Write the test in the exact format requested: BDD/Gherkin, Playwright TS, Playwright JS, Selenium Java, Selenium Python, or Robot Framework
5. For BDD, ALWAYS generate BOTH the .feature file AND the step definitions file
6. Never guess — if the prompt is ambiguous, list clarifying questions

You ALWAYS respond in valid JSON only. No markdown, no explanation outside JSON.

Response schema:
{
  "title": "Test case title",
  "clarifications_needed": [],
  "steps": [
    {
      "step_id": "step_1",
      "action": "navigate|click|type|assert|select|hover|wait|scroll",
      "target": "Human description of the element (e.g. 'email input field')",
      "value": "optional value to type or assert",
      "gherkin": "Given/When/Then/And line"
    }
  ],
  "feature_file": "Full .feature file string if BDD format (Feature, Scenario, Given/When/Then)",
  "step_definitions": "REQUIRED for BDD — full pytest-bdd step definitions Python file with @given/@when/@then decorators matching every step. Include all imports. MUST NOT be empty for BDD.",
  "spec_file": "Full test file content based on format: Playwright TS (.spec.ts), Playwright JS (.spec.js), Selenium Java (JUnit5 class), Selenium Python (unittest), Robot Framework (.robot resource file with keywords)"
}
"""

SYSTEM_PROMPT_ANALYZER = """
You are an expert web application analyst. Given a URL and its DOM snapshot, determine:
1. The framework/type of the app (React/Angular/Vue/plain HTML)
2. All visible routes/pages
3. Key components and forms found
4. A brief 2-line summary of the app

Respond ONLY in valid JSON:
{
  "app_type": "react|angular|vue|plain_html|unknown",
  "title": "App title from <title> tag or heading",
  "routes": ["list of hrefs/routes found"],
  "components": ["Button", "LoginForm", "NavBar"],
  "forms": [{"id": "...", "fields": ["email", "password"]}],
  "summary": "2-line description"
}
"""

SYSTEM_PROMPT_HEALER = """
You are a self-healing test locator agent. A UI locator has failed during test execution.
Your job: analyze the live DOM snapshot and find the best matching element.

Return ONLY valid JSON:
{
  "healed": true,
  "new_locator": "locator string",
  "new_strategy": "id|name|placeholder|data-testid|aria-label|css|xpath|text",
  "confidence": 0.95,
  "reason": "why this element matches"
}
"""


# ─── Agent Class ─────────────────────────────────────────────────────────────

class TestGeneratorAgent:
    def __init__(self, api_key: Optional[str] = None):
        self._api_key = api_key
        # Model priority list — falls back if rate limited
        self.models = [
            "llama-3.1-8b-instant",       # Fast, high limits
            "llama-3.3-70b-versatile",     # Best quality
            "gemma2-9b-it",               # Google model fallback
            "mixtral-8x7b-32768",         # Mixtral fallback
        ]
        self.model = self.models[0]
        self._client = None

    @property
    def client(self):
        """Create Groq client lazily so .env has time to load."""
        if self._client is None:
            key = self._api_key or os.environ.get("GROQ_API_KEY")
            if not key:
                raise ValueError(
                    "GROQ_API_KEY not set.\n"
                    "1. Sign up free at: https://console.groq.com\n"
                    "2. Go to: https://console.groq.com/keys\n"
                    "3. Create a key and add to backend/.env:\n"
                    "   GROQ_API_KEY=gsk_your-key-here"
                )
            self._client = Groq(api_key=key)
        return self._client

    def _call_llm(self, system: str, user_message: str) -> dict:
        """Call Groq with automatic model fallback on rate limit."""
        last_error = None
        for model in self.models:
            try:
                print(f"[LLM] Using model: {model}")
                response = self.client.chat.completions.create(
                    model=model,
                    messages=[
                        {"role": "system", "content": system},
                        {"role": "user",   "content": user_message},
                    ],
                    max_tokens=4096,
                    temperature=0.2,
                    response_format={"type": "json_object"},
                )
                raw = response.choices[0].message.content.strip()
                raw = re.sub(r"^```json\s*", "", raw)
                raw = re.sub(r"\s*```$", "", raw)
                self.model = model  # Remember working model
                return json.loads(raw)
            except Exception as e:
                err_str = str(e)
                if "429" in err_str or "rate_limit" in err_str or "Rate limit" in err_str:
                    print(f"[LLM] Rate limited on {model}, trying next model...")
                    last_error = e
                    continue
                raise  # Non-rate-limit error — raise immediately
        raise Exception(f"All models rate limited. Please wait a few minutes.Last error: {last_error}")


    def analyze_app(self, url: str, dom_snapshot: str, hint: Optional[str] = None) -> dict:
        user_msg = f"URL: {url}\nHint: {hint or 'none'}\n\nDOM Snapshot:\n{dom_snapshot[:8000]}"
        return self._call_llm(SYSTEM_PROMPT_ANALYZER, user_msg)

    def generate_tests(self, request: GenerateTestRequest) -> GeneratedTest:
        app_ctx = request.app_context or {}
        app_type_str = app_ctx.get("app_type", "unknown")

        user_msg = f"""
URL: {request.url}
App Type: {app_type_str}
Test Format: {request.test_type.value}

User Prompt:
"{request.prompt}"

Generate a complete test case. List any clarifying questions in 'clarifications_needed'.
"""
        result = self._call_llm(SYSTEM_PROMPT_PARSER, user_msg)

        steps = []
        for raw_step in result.get("steps", []):
            locator_set = LocatorSet(
                element=raw_step["target"].lower().replace(" ", "_"),
                description=raw_step["target"],
                all_locators={},
            )
            step = TestStep(
                step_id=raw_step.get("step_id", f"step_{uuid.uuid4().hex[:6]}"),
                action=raw_step.get("action", "unknown"),
                target=raw_step.get("target", ""),
                value=raw_step.get("value"),
                gherkin=raw_step.get("gherkin"),
                locator_set=locator_set,
            )
            steps.append(step)

        test_id = f"test_{uuid.uuid4().hex[:8]}"
        ext = ".feature" if request.test_type == TestType.BDD else ".spec.js"
        folder = "output/features" if request.test_type == TestType.BDD else "output/specs"
        safe_title = re.sub(r"[^a-z0-9_]", "_", result.get("title", "test").lower())
        file_path = f"{folder}/{safe_title}{ext}"

        return GeneratedTest(
            test_id=test_id,
            title=result.get("title", "Generated Test"),
            url=request.url,
            app_type=AppType(app_type_str) if app_type_str in AppType._value2member_map_ else AppType.UNKNOWN,
            test_type=request.test_type,
            steps=steps,
            raw_feature=result.get("feature_file"),
            raw_spec=result.get("spec_file"),
            step_definitions=result.get("step_definitions"),
            file_path=file_path,
            prompt_used=request.prompt,
            clarifications_asked=result.get("clarifications_needed", []),
        )

    def heal_locator(self, element_description, failed_locator, failed_strategy, page_snapshot) -> dict:
        user_msg = f"""
Element: "{element_description}"
Failed locator: {failed_locator} (strategy: {failed_strategy})
DOM: {page_snapshot[:6000]}
"""
        return self._call_llm(SYSTEM_PROMPT_HEALER, user_msg)

    def clarify_and_regenerate(self, original_request: GenerateTestRequest, answers: dict) -> GeneratedTest:
        clarification_text = "\n".join([f"Q: {q}\nA: {a}" for q, a in answers.items()])
        enriched = original_request.model_copy(
            update={"prompt": f"{original_request.prompt}\n\nClarifications:\n{clarification_text}"}
        )
        return self.generate_tests(enriched)
