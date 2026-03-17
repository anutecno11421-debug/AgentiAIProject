"""
Locator Harvester (Layer 2)
For every interactive element on a page, collects ALL possible locators:
  - id, name, placeholder, data-testid, aria-label
  - CSS selector (unique)
  - XPath (absolute + relative)
  - Text content
Stores them in priority order for the self-healing engine (Layer 3).
"""
import asyncio
import json
import re
from pathlib import Path
from datetime import datetime
from typing import Optional

from playwright.async_api import async_playwright, Page, ElementHandle


# ─── Locator Priority Order ───────────────────────────────────────────────────
# Lower index = higher priority (used by self-healing engine)
LOCATOR_PRIORITY = [
    "id",
    "data-testid",
    "name",
    "placeholder",
    "aria-label",
    "css",
    "xpath",
    "text",
]

INTERACTABLE_SELECTORS = [
    "input", "button", "select", "textarea", "a[href]",
    "[role='button']", "[role='link']", "[role='checkbox']",
    "[role='radio']", "[role='tab']", "[role='menuitem']",
    "[onclick]", "[data-testid]", "[data-cy]",
    "label", "form",
]


# ─── Per-Element Locator Extraction ──────────────────────────────────────────

HARVEST_SCRIPT = """
(el) => {
    const res = {};

    // --- Attribute-based locators ---
    if (el.id) res.id = '#' + el.id;
    if (el.name) res.name = `[name="${el.name}"]`;
    if (el.placeholder) res.placeholder = `[placeholder="${el.placeholder}"]`;

    const testid = el.getAttribute('data-testid') || el.getAttribute('data-cy') || el.getAttribute('data-qa');
    if (testid) res['data-testid'] = `[data-testid="${testid}"]`;

    const aria = el.getAttribute('aria-label');
    if (aria) res['aria-label'] = `[aria-label="${aria}"]`;

    // --- Text content (for buttons/links) ---
    const text = el.innerText?.trim();
    if (text && text.length < 80 && !text.includes('\\n')) {
        res.text = text;
    }

    // --- CSS selector (unique path) ---
    const getCss = (node) => {
        if (node.id) return '#' + node.id;
        let path = node.tagName.toLowerCase();
        if (node.className && typeof node.className === 'string') {
            const cls = node.className.trim().split(/\\s+/).slice(0, 2).join('.');
            if (cls) path += '.' + cls;
        }
        const parent = node.parentElement;
        if (!parent || parent === document.body) return path;
        const siblings = [...parent.children].filter(c => c.tagName === node.tagName);
        if (siblings.length > 1) {
            const idx = siblings.indexOf(node) + 1;
            path += `:nth-of-type(${idx})`;
        }
        return getCss(parent) + ' > ' + path;
    };
    try { res.css = getCss(el); } catch(e) {}

    // --- XPath (absolute) ---
    const getXPath = (node) => {
        if (node === document.body) return '/html/body';
        const parent = node.parentElement;
        const siblings = [...parent.children].filter(c => c.tagName === node.tagName);
        const idx = siblings.indexOf(node) + 1;
        const tag = node.tagName.toLowerCase();
        return getXPath(parent) + '/' + tag + (siblings.length > 1 ? `[${idx}]` : '');
    };
    try { res.xpath = getXPath(el); } catch(e) {}

    // --- Relative XPath (more readable) ---
    if (el.id) res.xpath_relative = `//*[@id="${el.id}"]`;
    else if (aria) res.xpath_relative = `//*[@aria-label="${aria}"]`;
    else if (text && text.length < 60) res.xpath_relative = `//*[normalize-space(text())="${text}"]`;

    // --- Element metadata ---
    res._tag = el.tagName.toLowerCase();
    res._type = el.type || null;
    res._visible = el.offsetParent !== null;
    res._rect = JSON.stringify(el.getBoundingClientRect());

    return res;
}
"""


class LocatorHarvester:
    """
    Harvests all locators for every interactive element on a page.
    Produces a structured locator map, priority-sorted per element.
    """

    def __init__(self, headless: bool = True, timeout: int = 30000):
        self.headless = headless
        self.timeout = timeout

    async def harvest(self, url: str, dom_snapshot_path: Optional[str] = None) -> dict:
        """
        Open the URL (or load from DOM snapshot) and harvest all locators.
        Returns structured locator map.
        """
        async with async_playwright() as pw:
            browser = await pw.chromium.launch(headless=self.headless)
            context = await browser.new_context(viewport={"width": 1440, "height": 900})
            page: Page = await context.new_page()

            try:
                if dom_snapshot_path and Path(dom_snapshot_path).exists():
                    await page.goto(f"file://{Path(dom_snapshot_path).resolve()}")
                else:
                    await page.goto(url, wait_until="networkidle", timeout=self.timeout)
                    await page.wait_for_timeout(1500)

                elements_data = await self._harvest_all_elements(page)
                locator_map = self._build_locator_map(elements_data)

                # Save to disk
                saved_path = self._save_locator_map(url, locator_map)

                return {
                    "url": url,
                    "element_count": len(locator_map),
                    "locator_map": locator_map,
                    "saved_path": saved_path,
                    "harvested_at": datetime.now().isoformat(),
                }

            finally:
                await context.close()
                await browser.close()

    async def _harvest_all_elements(self, page: Page) -> list[dict]:
        """Find all interactable elements and extract locators for each."""
        selector = ", ".join(INTERACTABLE_SELECTORS)
        handles: list[ElementHandle] = await page.query_selector_all(selector)

        results = []
        seen_ids = set()

        for handle in handles:
            try:
                data = await page.evaluate(HARVEST_SCRIPT, handle)
                if not data:
                    continue

                # Deduplicate by id or css
                dedup_key = data.get("id") or data.get("css", "")
                if dedup_key in seen_ids:
                    continue
                seen_ids.add(dedup_key)

                results.append(data)
            except Exception:
                continue  # Skip stale/hidden elements

        return results

    def _build_locator_map(self, elements_data: list[dict]) -> dict:
        """
        Transform raw element data into a priority-sorted locator map.
        Key = element description, Value = {strategy: locator, ...}
        """
        locator_map = {}

        for i, el in enumerate(elements_data):
            tag = el.get("_tag", "element")
            elem_type = el.get("_type", "")
            text = el.get("text", "")
            aria = el.get("aria-label", "")
            name = el.get("name", "")
            placeholder = el.get("placeholder", "")

            # Build human-readable element key
            label = (
                aria or text or placeholder or name
                or el.get("id", "").lstrip("#")
                or f"{tag}_{i}"
            )
            label = re.sub(r"[^a-z0-9_ ]", "", label.lower()).strip().replace(" ", "_")[:50]
            if not label:
                label = f"{tag}_{i}"

            # Ensure unique keys
            base_label = label
            counter = 1
            while label in locator_map:
                label = f"{base_label}_{counter}"
                counter += 1

            # Build priority-ordered locator dict (skip metadata keys)
            locators = {}
            for strategy in LOCATOR_PRIORITY:
                val = el.get(strategy)
                if val:
                    locators[strategy] = val

            # Also store relative xpath if available
            if el.get("xpath_relative"):
                locators["xpath_relative"] = el["xpath_relative"]

            locator_map[label] = {
                "description": label.replace("_", " "),
                "tag": tag,
                "type": elem_type,
                "visible": el.get("_visible", True),
                "locators": locators,                # All available locators
                "primary": self._pick_primary(locators),  # Best locator to use first
                "primary_strategy": self._pick_primary_strategy(locators),
                "healed": False,
                "collapsed": False,
                "all_locators_count": len(locators),
            }

        return locator_map

    def _pick_primary(self, locators: dict) -> Optional[str]:
        """Return the highest-priority available locator value."""
        for strategy in LOCATOR_PRIORITY:
            if strategy in locators:
                return locators[strategy]
        return None

    def _pick_primary_strategy(self, locators: dict) -> Optional[str]:
        """Return the strategy name of the highest-priority locator."""
        for strategy in LOCATOR_PRIORITY:
            if strategy in locators:
                return strategy
        return None

    def _save_locator_map(self, url: str, locator_map: dict) -> str:
        """Persist locator map to JSON."""
        safe = re.sub(r"[^a-z0-9]", "_", url.lower())[:40]
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = Path("browser/snapshots") / f"{safe}_{ts}_locators.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(locator_map, indent=2), encoding="utf-8")
        return str(path)


# ─── Sync wrapper ─────────────────────────────────────────────────────────────

def harvest_sync(url: str, dom_snapshot_path: Optional[str] = None) -> dict:
    """Sync wrapper for FastAPI routes."""
    return asyncio.run(LocatorHarvester().harvest(url, dom_snapshot_path))
