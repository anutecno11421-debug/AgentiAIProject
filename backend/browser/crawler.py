"""
Browser Crawler (Layer 2)
Opens a real browser via Playwright, navigates to the URL,
captures full DOM snapshot, detects app framework, maps routes & forms.
"""
import asyncio
import json
import re
from pathlib import Path
from datetime import datetime
from typing import Optional

from playwright.async_api import async_playwright, Page, Browser, BrowserContext

SNAPSHOTS_DIR = Path("browser/snapshots")
SNAPSHOTS_DIR.mkdir(parents=True, exist_ok=True)


# ─── App Type Detection ───────────────────────────────────────────────────────

def detect_app_type(html: str, scripts: list[str]) -> str:
    """Detect frontend framework from DOM + script tags."""
    html_lower = html.lower()
    script_text = " ".join(scripts).lower()

    if "ng-version" in html_lower or "angular" in script_text or "_nghost" in html_lower:
        return "angular"
    if "react" in script_text or "__react" in html_lower or "data-reactroot" in html_lower:
        return "react"
    if "vue" in script_text or "__vue" in html_lower or "data-v-" in html_lower:
        return "vue"
    if "next" in script_text or "__next" in html_lower:
        return "react"  # Next.js is React-based
    return "plain_html"


# ─── Route Mapper ─────────────────────────────────────────────────────────────

async def map_routes(page: Page) -> list[str]:
    """Extract all internal hrefs from anchor tags."""
    links = await page.eval_on_selector_all(
        "a[href]",
        "els => els.map(el => el.getAttribute('href'))"
    )
    base = page.url.rstrip("/")
    routes = set()
    for href in links:
        if href and not href.startswith(("mailto:", "tel:", "javascript:", "#")):
            if href.startswith("/"):
                routes.add(base + href)
            elif href.startswith("http"):
                if base in href:
                    routes.add(href)
            else:
                routes.add(f"{base}/{href}")
    return sorted(routes)[:30]  # Cap at 30 routes


# ─── Form Mapper ─────────────────────────────────────────────────────────────

async def map_forms(page: Page) -> list[dict]:
    """Extract all forms and their input fields."""
    return await page.evaluate("""
        () => {
            const forms = [];
            document.querySelectorAll('form').forEach((form, i) => {
                const fields = [];
                form.querySelectorAll('input, textarea, select, button').forEach(el => {
                    fields.push({
                        tag: el.tagName.toLowerCase(),
                        type: el.type || null,
                        id: el.id || null,
                        name: el.name || null,
                        placeholder: el.placeholder || null,
                        'aria-label': el.getAttribute('aria-label') || null,
                        value: el.tagName === 'BUTTON' ? el.innerText.trim() : null
                    });
                });
                forms.push({
                    form_index: i,
                    id: form.id || null,
                    action: form.action || null,
                    method: form.method || 'get',
                    fields
                });
            });
            return forms;
        }
    """)


# ─── Component Detector ───────────────────────────────────────────────────────

async def detect_components(page: Page) -> list[str]:
    """Heuristically detect named UI components from class names and custom elements."""
    raw = await page.evaluate("""
        () => {
            const names = new Set();
            // Custom elements (e.g. <app-header>, <mat-button>)
            document.querySelectorAll('*').forEach(el => {
                if (el.tagName.includes('-')) names.add(el.tagName.toLowerCase());
            });
            // Common class-based component patterns
            document.querySelectorAll('[class]').forEach(el => {
                el.className.toString().split(' ').forEach(cls => {
                    if (/^(nav|header|footer|modal|dialog|form|btn|button|card|table|sidebar|menu|toolbar)/i.test(cls)) {
                        names.add(cls);
                    }
                });
            });
            return [...names].slice(0, 40);
        }
    """)
    return raw


# ─── Main Crawler ─────────────────────────────────────────────────────────────

class BrowserCrawler:
    """
    Playwright-powered real browser crawler.
    Captures DOM, detects app type, maps routes/forms/components.
    """

    def __init__(self, headless: bool = True, timeout: int = 30000):
        self.headless = headless
        self.timeout = timeout

    async def crawl(self, url: str, hint: Optional[str] = None) -> dict:
        """
        Open URL in real browser and return full analysis snapshot.
        Returns a dict compatible with AppAnalysis schema.
        """
        async with async_playwright() as pw:
            browser: Browser = await pw.chromium.launch(headless=self.headless)
            context: BrowserContext = await browser.new_context(
                viewport={"width": 1440, "height": 900},
                user_agent="Mozilla/5.0 (compatible; AgenticTestBot/1.0)",
            )
            page: Page = await context.new_page()

            try:
                await page.goto(url, wait_until="networkidle", timeout=self.timeout)
                await page.wait_for_timeout(1500)  # Let JS frameworks render

                # Capture data
                title = await page.title()
                html = await page.content()
                scripts = await page.eval_on_selector_all(
                    "script[src]", "els => els.map(el => el.src)"
                )
                screenshot_path = self._save_screenshot_path(url)
                await page.screenshot(path=screenshot_path, full_page=True)

                # Analyze
                app_type = detect_app_type(html, scripts)
                routes = await map_routes(page)
                forms = await map_forms(page)
                components = await detect_components(page)

                # Save DOM snapshot
                snapshot_path = self._save_snapshot(url, html)

                result = {
                    "url": url,
                    "app_type": app_type,
                    "title": title,
                    "routes": routes,
                    "forms": forms,
                    "components": components,
                    "dom_snapshot_path": snapshot_path,
                    "screenshot_path": screenshot_path,
                    "dom_length": len(html),
                    "crawled_at": datetime.now().isoformat(),
                    "summary": f"{app_type.upper()} app '{title}' with {len(forms)} form(s), {len(routes)} route(s), {len(components)} component(s).",
                }

                # Also save JSON manifest
                self._save_manifest(url, result)
                return result

            finally:
                await context.close()
                await browser.close()

    def _save_snapshot(self, url: str, html: str) -> str:
        name = self._url_to_filename(url)
        path = SNAPSHOTS_DIR / f"{name}_dom.html"
        path.write_text(html, encoding="utf-8")
        return str(path)

    def _save_screenshot_path(self, url: str) -> str:
        name = self._url_to_filename(url)
        path = SNAPSHOTS_DIR / f"{name}_screenshot.png"
        return str(path)

    def _save_manifest(self, url: str, data: dict):
        name = self._url_to_filename(url)
        path = SNAPSHOTS_DIR / f"{name}_manifest.json"
        # Exclude large dom from manifest
        manifest = {k: v for k, v in data.items() if k != "dom_snapshot_path"}
        path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    def _url_to_filename(self, url: str) -> str:
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe = re.sub(r"[^a-z0-9]", "_", url.lower())[:40]
        return f"{safe}_{ts}"


# ─── Sync wrapper for FastAPI ─────────────────────────────────────────────────

def crawl_sync(url: str, hint: Optional[str] = None) -> dict:
    """Sync wrapper — use this from FastAPI routes."""
    return asyncio.run(BrowserCrawler().crawl(url, hint))
