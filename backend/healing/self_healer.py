"""
Self-Healing Engine (Layer 3)
When a locator fails during test execution:
  1. Try each locator in the priority fallback chain
  2. If all fail, re-scan the live DOM via AI
  3. Promote the winning locator to primary
  4. Log the heal event
  5. After test pass: collapse unused locators

Also monitors for UI changes and triggers re-harvest automatically.
"""
import asyncio
import uuid
from typing import Optional
from playwright.async_api import Page

from db.locator_db import (
    get_locator_set, update_primary_locator, collapse_locators,
    log_heal_event, bulk_upsert_locator_map, get_all_locators_for_url
)
from agent.test_generator import TestGeneratorAgent
from browser.harvester import LocatorHarvester
from browser.snapshot_manager import detect_ui_changes_sync

# Priority order for fallback attempts
FALLBACK_ORDER = [
    "id", "data-testid", "name", "placeholder",
    "aria-label", "css", "xpath_relative", "xpath", "text"
]


# ─── Locator Tester ───────────────────────────────────────────────────────────

async def try_locator(page: Page, strategy: str, locator_value: str) -> bool:
    """
    Try to find an element using a specific locator.
    Returns True if element is found and visible.
    """
    try:
        if strategy == "xpath" or strategy == "xpath_relative":
            el = page.locator(f"xpath={locator_value}")
        elif strategy == "text":
            el = page.get_by_text(locator_value, exact=False)
        elif strategy == "id":
            el = page.locator(locator_value)   # already "#id" format
        else:
            el = page.locator(locator_value)

        count = await el.count()
        if count > 0:
            # Prefer visible elements
            return await el.first.is_visible()
        return False
    except Exception:
        return False


# ─── Fallback Chain ───────────────────────────────────────────────────────────

async def try_fallback_chain(
    page: Page,
    all_locators: dict,
    skip_strategy: str,
) -> tuple[Optional[str], Optional[str]]:
    """
    Try each locator in priority order, skipping the one that already failed.
    Returns (winning_locator, winning_strategy) or (None, None).
    """
    for strategy in FALLBACK_ORDER:
        if strategy == skip_strategy:
            continue
        locator_value = all_locators.get(strategy)
        if not locator_value:
            continue
        found = await try_locator(page, strategy, locator_value)
        if found:
            return locator_value, strategy
    return None, None


# ─── AI Re-Scan ───────────────────────────────────────────────────────────────

async def ai_rescan_and_heal(
    page: Page,
    element_description: str,
    failed_locator: str,
    failed_strategy: str,
    agent: TestGeneratorAgent,
) -> dict:
    """
    If the fallback chain fails entirely, use the AI agent to re-scan the DOM
    and find the best matching element.
    """
    page_html = await page.content()
    result = agent.heal_locator(
        element_description=element_description,
        failed_locator=failed_locator,
        failed_strategy=failed_strategy,
        page_snapshot=page_html,
    )
    return result  # {healed, new_locator, new_strategy, confidence, reason}


# ─── Main Self-Healer ─────────────────────────────────────────────────────────

class SelfHealingEngine:
    """
    Orchestrates the full self-healing pipeline:
    1. Detect failure
    2. Try fallback chain from DB
    3. If chain fails → AI re-scan
    4. Promote winner, log event, continue execution
    """

    def __init__(self):
        self.agent = TestGeneratorAgent()
        self.harvester = LocatorHarvester()

    async def heal(
        self,
        page: Page,
        url: str,
        element_key: str,
        failed_locator: str,
        failed_strategy: str,
        test_id: str = "unknown",
        step_id: str = "unknown",
    ) -> dict:
        """
        Main healing entry point. Call this when a locator fails.
        Returns:
          {
            healed: bool,
            locator: str,
            strategy: str,
            confidence: float,
            method: "fallback_chain" | "ai_rescan" | "failed",
            reason: str
          }
        """
        locator_set = get_locator_set(url, element_key)
        all_locators = locator_set["all_locators"] if locator_set else {}
        description = (locator_set or {}).get("description", element_key)

        # ── Step 1: Try fallback chain ────────────────────────────────────────
        winner_locator, winner_strategy = await try_fallback_chain(
            page, all_locators, skip_strategy=failed_strategy
        )

        if winner_locator:
            # Promote winner to primary in DB
            update_primary_locator(url, element_key, winner_locator, winner_strategy)
            log_heal_event(
                test_id=test_id, step_id=step_id, url=url, element_key=element_key,
                failed_locator=failed_locator, failed_strategy=failed_strategy,
                healed_locator=winner_locator, healed_strategy=winner_strategy,
                confidence=0.95, reason="Fallback chain succeeded",
                success=True,
            )
            return {
                "healed": True,
                "locator": winner_locator,
                "strategy": winner_strategy,
                "confidence": 0.95,
                "method": "fallback_chain",
                "reason": f"Primary locator failed. Healed via fallback: {winner_strategy}",
            }

        # ── Step 2: Detect UI change & re-harvest ─────────────────────────────
        print(f"[SelfHealing] Fallback chain exhausted for '{element_key}'. Checking UI changes...")
        try:
            diff = detect_ui_changes_sync(url)
            if diff.get("changed"):
                print(f"[SelfHealing] UI change detected! Re-harvesting locators for {url}...")
                harvest_result = await self.harvester.harvest(url)
                new_map = harvest_result.get("locator_map", {})
                bulk_upsert_locator_map(url, new_map)

                # Try fallback chain again with fresh locators
                fresh_set = get_locator_set(url, element_key)
                if fresh_set:
                    fresh_locators = fresh_set["all_locators"]
                    winner_locator, winner_strategy = await try_fallback_chain(
                        page, fresh_locators, skip_strategy=failed_strategy
                    )
                    if winner_locator:
                        update_primary_locator(url, element_key, winner_locator, winner_strategy)
                        log_heal_event(
                            test_id=test_id, step_id=step_id, url=url, element_key=element_key,
                            failed_locator=failed_locator, failed_strategy=failed_strategy,
                            healed_locator=winner_locator, healed_strategy=winner_strategy,
                            confidence=0.90, reason="Healed after UI change re-harvest",
                            success=True,
                        )
                        return {
                            "healed": True,
                            "locator": winner_locator,
                            "strategy": winner_strategy,
                            "confidence": 0.90,
                            "method": "re_harvest",
                            "reason": "UI changed. Re-harvested and found element.",
                        }
        except Exception as e:
            print(f"[SelfHealing] Re-harvest failed: {e}")

        # ── Step 3: AI re-scan ────────────────────────────────────────────────
        print(f"[SelfHealing] Attempting AI re-scan for '{element_key}'...")
        try:
            ai_result = await ai_rescan_and_heal(
                page=page,
                element_description=description,
                failed_locator=failed_locator,
                failed_strategy=failed_strategy,
                agent=self.agent,
            )
            if ai_result.get("healed") and ai_result.get("new_locator"):
                new_loc = ai_result["new_locator"]
                new_strat = ai_result["new_strategy"]
                confidence = float(ai_result.get("confidence", 0.7))

                # Verify it actually works in the browser
                verified = await try_locator(page, new_strat, new_loc)
                if verified:
                    # Save the new locator into DB
                    if locator_set:
                        all_locators[new_strat] = new_loc
                        update_primary_locator(url, element_key, new_loc, new_strat)
                    log_heal_event(
                        test_id=test_id, step_id=step_id, url=url, element_key=element_key,
                        failed_locator=failed_locator, failed_strategy=failed_strategy,
                        healed_locator=new_loc, healed_strategy=new_strat,
                        confidence=confidence, reason=ai_result.get("reason", "AI re-scan"),
                        success=True,
                    )
                    return {
                        "healed": True,
                        "locator": new_loc,
                        "strategy": new_strat,
                        "confidence": confidence,
                        "method": "ai_rescan",
                        "reason": ai_result.get("reason", "AI identified element in DOM"),
                    }
        except Exception as e:
            print(f"[SelfHealing] AI re-scan failed: {e}")

        # ── Step 4: Total failure ─────────────────────────────────────────────
        log_heal_event(
            test_id=test_id, step_id=step_id, url=url, element_key=element_key,
            failed_locator=failed_locator, failed_strategy=failed_strategy,
            healed_locator=None, healed_strategy=None,
            confidence=0.0, reason="All healing strategies exhausted",
            success=False,
        )
        return {
            "healed": False,
            "locator": None,
            "strategy": None,
            "confidence": 0.0,
            "method": "failed",
            "reason": "All healing strategies exhausted (fallback chain + re-harvest + AI scan)",
        }

    def collapse_passed_locators(self, url: str, passed_element_keys: list[str]):
        """
        After a test run passes, archive non-primary locators for each element.
        They remain in DB but are marked collapsed=True.
        """
        for key in passed_element_keys:
            collapse_locators(url, key)

    async def heal_sync(self, url: str, element_key: str, failed_locator: str,
                        failed_strategy: str, page_html: str,
                        test_id: str = "unknown", step_id: str = "unknown") -> dict:
        """
        Sync-compatible heal — uses AI only (no live browser page).
        Used from REST API when caller cannot pass a Playwright page object.
        """
        locator_set = get_locator_set(url, element_key)
        description = (locator_set or {}).get("description", element_key)

        result = self.agent.heal_locator(
            element_description=description,
            failed_locator=failed_locator,
            failed_strategy=failed_strategy,
            page_snapshot=page_html,
        )

        healed = result.get("healed", False)
        log_heal_event(
            test_id=test_id, step_id=step_id, url=url, element_key=element_key,
            failed_locator=failed_locator, failed_strategy=failed_strategy,
            healed_locator=result.get("new_locator"),
            healed_strategy=result.get("new_strategy"),
            confidence=float(result.get("confidence", 0)),
            reason=result.get("reason", ""),
            success=healed,
        )

        if healed and result.get("new_locator"):
            update_primary_locator(url, element_key, result["new_locator"], result["new_strategy"])

        return result
