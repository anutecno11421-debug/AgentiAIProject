"""
Step Executor (Layer 4)
Executes a single test step in a live Playwright browser.
Resolves locators from the DB, performs the action, and returns a step result.
If the locator fails → hands off to SelfHealingEngine automatically.
"""
import asyncio
import traceback
from datetime import datetime
from typing import Optional

from playwright.async_api import Page, TimeoutError as PWTimeout

from healing.self_healer import SelfHealingEngine, try_locator
from healing.locator_store import store

# Default timeouts
ACTION_TIMEOUT = 10_000   # 10s per action
WAIT_TIMEOUT   = 30_000   # 30s for navigation/networkidle

HEALER = SelfHealingEngine()


# ─── Step Result ──────────────────────────────────────────────────────────────

def make_result(
    step_id: str,
    action: str,
    target: str,
    status: str,                   # "passed" | "failed" | "skipped"
    locator_used: Optional[str],
    strategy_used: Optional[str],
    healed: bool = False,
    heal_method: Optional[str] = None,
    error: Optional[str] = None,
    screenshot: Optional[str] = None,
    duration_ms: int = 0,
) -> dict:
    return {
        "step_id": step_id,
        "action": action,
        "target": target,
        "status": status,
        "locator_used": locator_used,
        "strategy_used": strategy_used,
        "healed": healed,
        "heal_method": heal_method,
        "error": error,
        "screenshot": screenshot,
        "duration_ms": duration_ms,
        "executed_at": datetime.now().isoformat(),
    }


# ─── Locator Resolver ─────────────────────────────────────────────────────────

async def resolve_locator(
    page: Page,
    url: str,
    element_key: str,
    test_id: str,
    step_id: str,
) -> tuple[Optional[str], Optional[str], bool, Optional[str]]:
    """
    Resolve the best working locator for an element.
    Returns (locator_value, strategy, was_healed, heal_method).
    """
    primary_locator, primary_strategy = store.get_primary_locator(url, element_key)

    # Try primary first
    if primary_locator and primary_strategy:
        if await try_locator(page, primary_strategy, primary_locator):
            return primary_locator, primary_strategy, False, None

    # Primary failed → self-heal
    page_html = await page.content()
    heal_result = await HEALER.heal_sync(
        url=url,
        element_key=element_key,
        failed_locator=primary_locator or "unknown",
        failed_strategy=primary_strategy or "unknown",
        page_html=page_html,
        test_id=test_id,
        step_id=step_id,
    )

    if heal_result.get("healed"):
        return (
            heal_result["new_locator"],
            heal_result["new_strategy"],
            True,
            heal_result.get("method", "healed"),
        )

    return None, None, False, None


# ─── Action Performers ────────────────────────────────────────────────────────

async def _get_locator_obj(page: Page, strategy: str, locator: str):
    if strategy in ("xpath", "xpath_relative"):
        return page.locator(f"xpath={locator}")
    elif strategy == "text":
        return page.get_by_text(locator, exact=False)
    else:
        return page.locator(locator)


async def do_navigate(page: Page, url: str) -> None:
    await page.goto(url, wait_until="networkidle", timeout=WAIT_TIMEOUT)


async def do_click(page: Page, locator: str, strategy: str) -> None:
    el = await _get_locator_obj(page, strategy, locator)
    await el.first.click(timeout=ACTION_TIMEOUT)


async def do_type(page: Page, locator: str, strategy: str, value: str) -> None:
    el = await _get_locator_obj(page, strategy, locator)
    await el.first.fill(value, timeout=ACTION_TIMEOUT)


async def do_clear(page: Page, locator: str, strategy: str) -> None:
    el = await _get_locator_obj(page, strategy, locator)
    await el.first.clear(timeout=ACTION_TIMEOUT)


async def do_select(page: Page, locator: str, strategy: str, value: str) -> None:
    el = await _get_locator_obj(page, strategy, locator)
    await el.first.select_option(value, timeout=ACTION_TIMEOUT)


async def do_hover(page: Page, locator: str, strategy: str) -> None:
    el = await _get_locator_obj(page, strategy, locator)
    await el.first.hover(timeout=ACTION_TIMEOUT)


async def do_assert_visible(page: Page, locator: str, strategy: str) -> None:
    el = await _get_locator_obj(page, strategy, locator)
    await el.first.wait_for(state="visible", timeout=ACTION_TIMEOUT)


async def do_assert_text(page: Page, locator: str, strategy: str, value: str) -> None:
    el = await _get_locator_obj(page, strategy, locator)
    actual = await el.first.inner_text()
    assert value.lower() in actual.lower(), f"Expected '{value}' in text, got '{actual}'"


async def do_assert_url(page: Page, value: str) -> None:
    current = page.url
    assert value.lower() in current.lower(), f"Expected URL to contain '{value}', got '{current}'"


async def do_wait(page: Page, value: str) -> None:
    """Wait for ms (numeric) or selector."""
    try:
        ms = int(value)
        await page.wait_for_timeout(ms)
    except ValueError:
        await page.wait_for_selector(value, timeout=WAIT_TIMEOUT)


async def do_scroll(page: Page, locator: str, strategy: str) -> None:
    el = await _get_locator_obj(page, strategy, locator)
    await el.first.scroll_into_view_if_needed()


async def do_press_key(page: Page, locator: str, strategy: str, value: str) -> None:
    el = await _get_locator_obj(page, strategy, locator)
    await el.first.press(value)


# ─── Step Executor ────────────────────────────────────────────────────────────

class StepExecutor:
    """Executes a single TestStep dict against a live Playwright page."""

    async def execute(
        self,
        page: Page,
        step: dict,
        url: str,
        test_id: str,
        screenshot_dir: str = "output/screenshots",
    ) -> dict:
        step_id     = step.get("step_id", "unknown")
        action      = (step.get("action") or "unknown").lower()
        target      = step.get("target", "")
        value       = step.get("value") or ""
        locator_set = step.get("locator_set") or {}
        element_key = locator_set.get("element") or target.lower().replace(" ", "_")[:50]

        start = __import__("time").monotonic()
        screenshot_path = None
        healed = False
        heal_method = None
        locator_used = None
        strategy_used = None

        try:
            # ── navigate doesn't need a locator ──────────────────────────────
            if action == "navigate":
                nav_url = value or url
                await do_navigate(page, nav_url)
                locator_used = nav_url
                strategy_used = "url"

            # ── assert_url doesn't need a locator either ──────────────────────
            elif action == "assert_url":
                await do_assert_url(page, value)
                locator_used = value
                strategy_used = "url"

            # ── wait ──────────────────────────────────────────────────────────
            elif action == "wait":
                await do_wait(page, value or "1000")

            # ── all other actions need a locator ─────────────────────────────
            else:
                locator_used, strategy_used, healed, heal_method = await resolve_locator(
                    page, url, element_key, test_id, step_id
                )

                if not locator_used:
                    raise Exception(f"Could not find element '{target}' — all healing strategies exhausted")

                if action == "click":
                    await do_click(page, locator_used, strategy_used)
                elif action in ("type", "fill", "input"):
                    await do_type(page, locator_used, strategy_used, value)
                elif action == "clear":
                    await do_clear(page, locator_used, strategy_used)
                elif action == "select":
                    await do_select(page, locator_used, strategy_used, value)
                elif action == "hover":
                    await do_hover(page, locator_used, strategy_used)
                elif action in ("assert", "assert_visible"):
                    await do_assert_visible(page, locator_used, strategy_used)
                elif action == "assert_text":
                    await do_assert_text(page, locator_used, strategy_used, value)
                elif action == "scroll":
                    await do_scroll(page, locator_used, strategy_used)
                elif action in ("press", "key"):
                    await do_press_key(page, locator_used, strategy_used, value)
                else:
                    raise Exception(f"Unknown action: '{action}'")

            duration_ms = int((__import__("time").monotonic() - start) * 1000)
            return make_result(
                step_id=step_id, action=action, target=target,
                status="passed",
                locator_used=locator_used, strategy_used=strategy_used,
                healed=healed, heal_method=heal_method,
                duration_ms=duration_ms,
            )

        except (PWTimeout, AssertionError, Exception) as e:
            duration_ms = int((__import__("time").monotonic() - start) * 1000)

            # Take failure screenshot
            try:
                import os
                os.makedirs(screenshot_dir, exist_ok=True)
                screenshot_path = f"{screenshot_dir}/{test_id}_{step_id}_fail.png"
                await page.screenshot(path=screenshot_path, full_page=False)
            except Exception:
                pass

            return make_result(
                step_id=step_id, action=action, target=target,
                status="failed",
                locator_used=locator_used, strategy_used=strategy_used,
                healed=healed, heal_method=heal_method,
                error=str(e),
                screenshot=screenshot_path,
                duration_ms=duration_ms,
            )
