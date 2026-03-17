"""
DOM Snapshot Manager
Captures, stores, diffs, and reloads DOM snapshots.
Used by the self-healing engine to detect UI changes and re-harvest locators.
"""
import asyncio
import hashlib
import json
import re
from pathlib import Path
from datetime import datetime
from typing import Optional

from playwright.async_api import async_playwright


SNAPSHOTS_DIR = Path("browser/snapshots")
INDEX_FILE = SNAPSHOTS_DIR / "snapshot_index.json"


def _load_index() -> dict:
    if INDEX_FILE.exists():
        return json.loads(INDEX_FILE.read_text())
    return {}


def _save_index(index: dict):
    SNAPSHOTS_DIR.mkdir(parents=True, exist_ok=True)
    INDEX_FILE.write_text(json.dumps(index, indent=2))


def _url_key(url: str) -> str:
    return hashlib.md5(url.encode()).hexdigest()[:12]


# ─── Snapshot Capture ─────────────────────────────────────────────────────────

async def capture_snapshot(url: str) -> dict:
    """
    Capture a full DOM snapshot of a live URL.
    Saves HTML + screenshot, returns metadata.
    """
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(headless=True)
        context = await browser.new_context(viewport={"width": 1440, "height": 900})
        page = await context.new_page()

        try:
            await page.goto(url, wait_until="networkidle", timeout=30000)
            await page.wait_for_timeout(1500)

            html = await page.content()
            title = await page.title()
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            key = _url_key(url)
            SNAPSHOTS_DIR.mkdir(parents=True, exist_ok=True)

            html_path = SNAPSHOTS_DIR / f"{key}_{ts}_dom.html"
            png_path = SNAPSHOTS_DIR / f"{key}_{ts}_screenshot.png"
            html_path.write_text(html, encoding="utf-8")
            await page.screenshot(path=str(png_path), full_page=True)

            snapshot_meta = {
                "url": url,
                "title": title,
                "html_path": str(html_path),
                "screenshot_path": str(png_path),
                "dom_hash": hashlib.md5(html.encode()).hexdigest(),
                "captured_at": datetime.now().isoformat(),
                "dom_length": len(html),
            }

            # Update index
            index = _load_index()
            if key not in index:
                index[key] = []
            index[key].append(snapshot_meta)
            index[key] = index[key][-10:]  # Keep last 10 snapshots per URL
            _save_index(index)

            return snapshot_meta

        finally:
            await context.close()
            await browser.close()


# ─── DOM Diff ────────────────────────────────────────────────────────────────

def diff_snapshots(old_html: str, new_html: str) -> dict:
    """
    Compare two DOM snapshots and report structural changes.
    Returns a summary of what changed (added/removed IDs, form fields, etc.)
    """
    def extract_ids(html: str) -> set:
        return set(re.findall(r'id=["\']([^"\']+)["\']', html))

    def extract_names(html: str) -> set:
        return set(re.findall(r'name=["\']([^"\']+)["\']', html))

    def extract_testids(html: str) -> set:
        return set(re.findall(r'data-testid=["\']([^"\']+)["\']', html))

    def extract_classes(html: str) -> set:
        all_cls = re.findall(r'class=["\']([^"\']+)["\']', html)
        return set(c for cls in all_cls for c in cls.split())

    old_ids = extract_ids(old_html)
    new_ids = extract_ids(new_html)
    old_names = extract_names(old_html)
    new_names = extract_names(new_html)

    added_ids = new_ids - old_ids
    removed_ids = old_ids - new_ids
    added_names = new_names - old_names
    removed_names = old_names - new_names

    dom_hash_changed = (
        hashlib.md5(old_html.encode()).hexdigest()
        != hashlib.md5(new_html.encode()).hexdigest()
    )

    return {
        "changed": dom_hash_changed,
        "added_ids": list(added_ids),
        "removed_ids": list(removed_ids),
        "added_names": list(added_names),
        "removed_names": list(removed_names),
        "old_dom_length": len(old_html),
        "new_dom_length": len(new_html),
        "size_delta": len(new_html) - len(old_html),
    }


# ─── Snapshot Loader ─────────────────────────────────────────────────────────

def get_latest_snapshot(url: str) -> Optional[dict]:
    """Return the most recent snapshot metadata for a URL."""
    key = _url_key(url)
    index = _load_index()
    snapshots = index.get(key, [])
    return snapshots[-1] if snapshots else None


def get_snapshot_html(url: str) -> Optional[str]:
    """Return the HTML content of the latest snapshot for a URL."""
    meta = get_latest_snapshot(url)
    if meta and Path(meta["html_path"]).exists():
        return Path(meta["html_path"]).read_text(encoding="utf-8")
    return None


def list_snapshots(url: Optional[str] = None) -> list:
    """List all snapshots, optionally filtered by URL."""
    index = _load_index()
    if url:
        key = _url_key(url)
        return index.get(key, [])
    return [snap for snaps in index.values() for snap in snaps]


# ─── Change Detector ─────────────────────────────────────────────────────────

async def detect_ui_changes(url: str) -> dict:
    """
    Capture a fresh snapshot and compare with the last saved one.
    Returns diff report — used by self-healing engine to trigger re-harvest.
    """
    old_html = get_snapshot_html(url)
    new_meta = await capture_snapshot(url)
    new_html = Path(new_meta["html_path"]).read_text(encoding="utf-8")

    if not old_html:
        return {
            "url": url,
            "changed": False,
            "reason": "No previous snapshot to compare",
            "new_snapshot": new_meta,
        }

    diff = diff_snapshots(old_html, new_html)
    return {
        "url": url,
        **diff,
        "new_snapshot": new_meta,
    }


# ─── Sync wrappers ────────────────────────────────────────────────────────────

def capture_snapshot_sync(url: str) -> dict:
    return asyncio.run(capture_snapshot(url))

def detect_ui_changes_sync(url: str) -> dict:
    return asyncio.run(detect_ui_changes(url))
