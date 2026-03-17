"""
Locator Store
High-level interface for locator lifecycle management:
  - Save a full harvested locator map
  - Look up locators for a test step
  - Promote healed locators
  - Collapse after pass
  - Query stats & history
"""
from typing import Optional
from db.locator_db import (
    bulk_upsert_locator_map, get_locator_set,
    get_all_locators_for_url, update_primary_locator,
    collapse_locators, get_heal_events, get_stats,
    create_test_run, finish_test_run, get_test_runs,
)


class LocatorStore:
    """
    Single interface to interact with the locator database.
    Used by: test runner, self-healer, API routes.
    """

    # ── Harvest / Save ────────────────────────────────────────────────────────

    def save_locator_map(self, url: str, locator_map: dict) -> int:
        """
        Persist a full locator map from the harvester.
        Returns number of elements saved.
        """
        return bulk_upsert_locator_map(url, locator_map)

    # ── Lookup ────────────────────────────────────────────────────────────────

    def get_element(self, url: str, element_key: str) -> Optional[dict]:
        """Get all data for a single element."""
        return get_locator_set(url, element_key)

    def get_primary_locator(self, url: str, element_key: str) -> tuple[Optional[str], Optional[str]]:
        """
        Returns (locator_value, strategy) for the best current locator.
        This is what the test runner should use first.
        """
        record = get_locator_set(url, element_key)
        if record:
            return record.get("primary_locator"), record.get("primary_strategy")
        return None, None

    def get_all_for_url(self, url: str) -> list[dict]:
        """Get all element locator sets for a URL."""
        return get_all_locators_for_url(url)

    def get_fallback_locators(self, url: str, element_key: str, skip_strategy: str) -> list[tuple]:
        """
        Return all locators for an element EXCEPT the one that failed.
        Returns list of (strategy, locator_value) in priority order.
        """
        from healing.self_healer import FALLBACK_ORDER
        record = get_locator_set(url, element_key)
        if not record:
            return []
        all_locs = record.get("all_locators", {})
        return [
            (strat, all_locs[strat])
            for strat in FALLBACK_ORDER
            if strat != skip_strategy and strat in all_locs
        ]

    # ── Promotion / Collapse ─────────────────────────────────────────────────

    def promote_locator(self, url: str, element_key: str, locator: str, strategy: str):
        """Promote a healed locator to primary."""
        update_primary_locator(url, element_key, locator, strategy)

    def collapse_element(self, url: str, element_key: str):
        """After test pass: archive non-primary locators for element."""
        collapse_locators(url, element_key)

    def collapse_all_for_run(self, url: str, passed_keys: list[str]):
        """Collapse all elements for a passed test run."""
        for key in passed_keys:
            collapse_locators(url, key)

    # ── Test Runs ─────────────────────────────────────────────────────────────

    def start_run(self, run_id: str, test_id: str, url: str, title: str):
        create_test_run(run_id, test_id, url, title)

    def end_run(self, run_id: str, status: str, steps: list, healed_count: int, error: Optional[str] = None):
        finish_test_run(run_id, status, steps, healed_count, error)

    def get_runs(self, test_id: Optional[str] = None) -> list[dict]:
        return get_test_runs(test_id)

    # ── Heal History ──────────────────────────────────────────────────────────

    def get_heal_history(self, url: Optional[str] = None, test_id: Optional[str] = None) -> list[dict]:
        return get_heal_events(url=url, test_id=test_id)

    # ── Stats ─────────────────────────────────────────────────────────────────

    def get_stats(self) -> dict:
        return get_stats()


# Singleton instance — import this in other modules
store = LocatorStore()
