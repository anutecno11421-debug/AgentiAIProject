"""
Test Runner — Opens a visible Chromium browser and executes test steps live.
Uses a dedicated thread+event loop to avoid Windows ProactorEventLoop conflicts with uvicorn.
"""
import asyncio
import threading
import uuid
import traceback as tb
from datetime import datetime
from pathlib import Path
from typing import Callable, Optional

Path("output/screenshots").mkdir(parents=True, exist_ok=True)
Path("output/reports").mkdir(parents=True, exist_ok=True)

from healing.self_healer import SelfHealingEngine
from db.locator_db import log_heal_event
_HEALER = SelfHealingEngine()

def clean_url(url: str) -> str:
    """Strip accidental prefixes like 'url:' that users sometimes type."""
    if not url:
        return url
    url = url.strip()
    # Remove common accidental prefixes
    for prefix in ("url:", "URL:", "Url:", "navigate to ", "go to "):
        if url.startswith(prefix):
            url = url[len(prefix):].strip()
    # Ensure it has a scheme
    if url and not url.startswith("http"):
        url = "https://" + url
    return url



# ─── Smart Element Finder ────────────────────────────────────────────────────

async def smart_find(page, target: str, value: str = ""):
    """
    Find an element by plain-English description.
    IMPORTANT: For input fields, ONLY return actual input elements, never links/anchors.
    Returns (locator_obj, locator_description_string).
    """
    t  = target.strip()
    tl = t.lower()

    NOISE = {"input", "field", "button", "box", "area", "text",
             "the", "a", "an", "for", "icon", "tab",
             "menu", "item", "element", "section", "page", "on"}

    keywords = [w for w in tl.replace("_", " ").split() if w not in NOISE and len(w) > 1]

    # Detect field types
    is_user   = any(k in tl for k in ["user", "username", "email", "login name", "account"])
    is_pass   = any(k in tl for k in ["password", "pass", "pwd", "secret"])
    is_domain = any(k in tl for k in ["domain", "tenant", "org"])
    is_link   = any(k in tl for k in ["link", "nav", "menu", "tab", "href"])
    is_btn    = any(k in tl for k in ["button", "submit", "login", "sign in", "log in", "click"])
    is_input  = any(k in tl for k in ["input", "field", "box", "username", "password",
                                       "email", "user", "pass", "domain", "tenant", "text"])

    strategies = []

    # PASSWORD — always use input[type=password] first, never match links
    if is_pass:
        strategies += [
            (page.locator('input[type="password"]'),         'input[type="password"]'),
            (page.locator('input[name*="pass"]'),            'input[name*="pass"]'),
            (page.locator('input[id*="pass"]'),              'input[id*="pass"]'),
            (page.locator('input[placeholder*="password"]'), 'input[placeholder*="password"]'),
            (page.locator('input[autocomplete="current-password"]'), 'input[autocomplete=current-password]'),
        ]
        return await _try_strategies(strategies)

    # USERNAME / EMAIL — only real input elements
    if is_user:
        strategies += [
            (page.locator('input[type="email"]'),            'input[type="email"]'),
            (page.locator('input[name*="user"]'),            'input[name*="user"]'),
            (page.locator('input[name*="email"]'),           'input[name*="email"]'),
            (page.locator('input[id*="user"]'),              'input[id*="user"]'),
            (page.locator('input[id*="email"]'),             'input[id*="email"]'),
            (page.locator('input[placeholder*="user"]'),     'input[placeholder*="user"]'),
            (page.locator('input[placeholder*="email"]'),    'input[placeholder*="email"]'),
            (page.locator('input[type="text"]').first,       'input[type="text"]:first'),
        ]
        if value and "@" in value:
            strategies.insert(0, (page.locator('input[type="email"]'), 'input[type="email"]'))
        return await _try_strategies(strategies)

    # DOMAIN / TENANT
    if is_domain:
        strategies += [
            (page.locator('input[name*="domain"]'),          'input[name*="domain"]'),
            (page.locator('input[id*="domain"]'),            'input[id*="domain"]'),
            (page.locator('input[name*="tenant"]'),          'input[name*="tenant"]'),
            (page.locator('input[placeholder*="domain"]'),   'input[placeholder*="domain"]'),
            (page.locator('input[placeholder*="tenant"]'),   'input[placeholder*="tenant"]'),
            (page.get_by_label("domain", exact=False),        'label=domain'),
            (page.get_by_placeholder("domain", exact=False),  'placeholder=domain'),
        ]
        return await _try_strategies(strategies)

    # SUBMIT BUTTON / LOGIN BUTTON
    if is_btn and not is_input:
        strategies += [
            (page.locator('button[type="submit"]'),              'button[type="submit"]'),
            (page.locator('input[type="submit"]'),               'input[type="submit"]'),
            (page.get_by_role("button", name="Login",    exact=False), 'role=button[Login]'),
            (page.get_by_role("button", name="Sign in",  exact=False), 'role=button[Sign in]'),
            (page.get_by_role("button", name="Log in",   exact=False), 'role=button[Log in]'),
            (page.get_by_role("button", name="Submit",   exact=False), 'role=button[Submit]'),
        ]
        for kw in keywords[:2]:
            strategies.append((page.get_by_role("button", name=kw, exact=False), f'role=button[{kw}]'))
        return await _try_strategies(strategies)

    # NAVIGATION LINKS
    if is_link and not is_input:
        for kw in keywords[:4]:
            strategies.append((page.get_by_role("link", name=kw, exact=False), f'role=link[{kw}]'))
            strategies.append((page.locator(f'a:has-text("{kw}")'), f'a:has-text("{kw}")'))
            strategies.append((page.locator(f'[href*="{kw}"]'), f'[href*="{kw}"]'))
        return await _try_strategies(strategies)

    # GENERIC INPUT FIELDS — only actual inputs, not links
    if is_input:
        for kw in keywords[:3]:
            strategies += [
                (page.locator(f'input[name*="{kw}"]'),        f'input[name*="{kw}"]'),
                (page.locator(f'input[id*="{kw}"]'),          f'input[id*="{kw}"]'),
                (page.locator(f'input[placeholder*="{kw}"]'), f'input[placeholder*="{kw}"]'),
                (page.get_by_label(kw, exact=False),            f'label="{kw}"'),
                (page.get_by_placeholder(kw, exact=False),      f'placeholder="{kw}"'),
            ]
        return await _try_strategies(strategies)

    # GENERAL — full target then keywords
    strategies.append((page.get_by_label(t, exact=False),                f'label="{t}"'))
    strategies.append((page.get_by_placeholder(t, exact=False),          f'placeholder="{t}"'))
    strategies.append((page.get_by_role("textbox", name=t, exact=False), f'textbox[{t}]'))
    strategies.append((page.get_by_role("button",  name=t, exact=False), f'button[{t}]'))
    strategies.append((page.get_by_role("link",    name=t, exact=False), f'link[{t}]'))
    strategies.append((page.get_by_text(t, exact=False),                 f'text="{t}"'))
    for kw in keywords[:3]:
        strategies.append((page.get_by_label(kw, exact=False),       f'label="{kw}"'))
        strategies.append((page.get_by_placeholder(kw, exact=False), f'placeholder="{kw}"'))
        strategies.append((page.get_by_role("link",   name=kw, exact=False), f'link[{kw}]'))
        strategies.append((page.get_by_role("button", name=kw, exact=False), f'button[{kw}]'))
        strategies.append((page.locator(f'[name*="{kw}"]'),   f'[name*="{kw}"]'))
        strategies.append((page.locator(f'[id*="{kw}"]'),     f'[id*="{kw}"]'))
        strategies.append((page.locator(f'a:has-text("{kw}")'), f'a:has-text("{kw}")'))

    return await _try_strategies(strategies)


async def _try_strategies(strategies):
    """Try each (locator, desc) pair and return first visible match."""
    for loc, desc in strategies:
        try:
            cnt = await loc.count()
            if cnt > 0:
                el = loc.first
                # Skip anchor/link elements when we expect inputs
                tag = await el.evaluate("el => el.tagName.toLowerCase()")
                if tag == "a":
                    continue
                if await el.is_visible():
                    return el, desc
        except Exception:
            continue
    return None, None


# ─── Single Step Executor ────────────────────────────────────────────────────

async def execute_step(page, step: dict, url: str, test_id: str) -> dict:
    import time
    step_id  = step.get("step_id", "s?")
    action   = (step.get("action") or "unknown").lower().strip()
    target   = step.get("target", "")
    value    = step.get("value") or ""
    start    = time.monotonic()
    locator_used  = None
    strategy_used = None
    healed_flag   = False

    try:
        if action == "navigate":
            dest = clean_url(value) if value else url
            await page.goto(dest, wait_until="domcontentloaded", timeout=30_000)
            await page.wait_for_timeout(800)
            locator_used  = dest
            strategy_used = "url"

        elif action == "wait":
            ms = int(value) if str(value).isdigit() else 1000
            await page.wait_for_timeout(ms)
            strategy_used = "wait"

        elif action == "assert_url":
            cur = page.url
            assert value.lower() in cur.lower(), f"URL '{cur}' doesn't contain '{value}'"
            locator_used  = cur
            strategy_used = "url"

        else:
            el, desc = await smart_find(page, target, value)

            # ── Self-Healing: 3 attempts ──────────────────────────────────────
            if el is None:
                print(f"         🩹 '{target}' not found — self-healing (3 attempts)...")

                # Attempt 1: Wait 2s — page may still be loading
                await page.wait_for_timeout(2000)
                el, desc = await smart_find(page, target, value)
                if el:
                    healed_flag = True
                    print(f"         ✅ Attempt 1 succeeded after wait: {desc}")

            if el is None:
                # Attempt 2: Scroll and retry
                try:
                    await page.evaluate("window.scrollTo(0, document.body.scrollHeight / 2)")
                    await page.wait_for_timeout(1000)
                    el, desc = await smart_find(page, target, value)
                    if el:
                        healed_flag = True
                        print(f"         ✅ Attempt 2 succeeded after scroll: {desc}")
                except Exception:
                    pass

            if el is None:
                # Attempt 3: Aggressive DOM scan with keywords
                target_lower = target.lower()
                stop_words = {"the","a","an","for","field","button","link","input","element",
                              "text","page","area","box","section","above","below","under","over"}
                keywords = [w for w in target_lower.split() if w not in stop_words and len(w) > 1]
                for kw in keywords[:4]:
                    for loc, ldesc in [
                        (page.locator(f'[class*="{kw}"]'),       f'[class*="{kw}"]'),
                        (page.locator(f'[data-testid*="{kw}"]'), f'[data-testid*="{kw}"]'),
                        (page.locator(f'span:has-text("{kw}")'),  f'span:has-text("{kw}")'),
                        (page.locator(f'div:has-text("{kw}")'),   f'div:has-text("{kw}")'),
                        (page.locator(f'td:has-text("{kw}")'),    f'td:has-text("{kw}")'),
                        (page.locator(f'li:has-text("{kw}")'),    f'li:has-text("{kw}")'),
                        (page.locator(f'h1:has-text("{kw}")'),    f'h1:has-text("{kw}")'),
                        (page.locator(f'h2:has-text("{kw}")'),    f'h2:has-text("{kw}")'),
                        (page.locator(f'p:has-text("{kw}")'),     f'p:has-text("{kw}")'),
                    ]:
                        try:
                            if await loc.count() > 0 and await loc.first.is_visible():
                                el = loc.first
                                desc = ldesc
                                healed_flag = True
                                print(f"         ✅ Attempt 3 DOM scan: {ldesc}")
                                break
                        except Exception:
                            continue
                    if el:
                        break

            if el is None:
                # Final: AI healer
                try:
                    from healing.self_healer import try_locator
                    heal_result = await _HEALER.heal(
                        page=page, url=url,
                        element_key=target.lower().replace(" ", "_")[:50],
                        failed_locator=target, failed_strategy="smart",
                        test_id=test_id, step_id=step_id,
                    )
                    if heal_result and heal_result.get("healed"):
                        new_loc   = heal_result.get("locator") or ""
                        new_strat = heal_result.get("strategy") or "css"
                        if new_loc and await try_locator(page, new_strat, new_loc):
                            el = page.locator(f"xpath={new_loc}") if "xpath" in new_strat else page.locator(new_loc)
                            desc = f"{new_strat}={new_loc}"
                            healed_flag = True
                            print(f"         ✅ AI healed: {new_loc}")
                except Exception as he:
                    print(f"         ⚠ AI heal error: {he}")

            if el is None:
                raise Exception(f"Element not found: '{target}' — all healing attempts failed")
            locator_used  = desc
            strategy_used = "smart"

            if action in ("type", "fill", "input"):
                await el.clear()
                await el.type(value, delay=60)
            elif action == "click":
                try:
                    await el.wait_for(state="visible", timeout=3000)
                    is_disabled = await el.is_disabled()
                    if is_disabled:
                        for _ in range(10):
                            await page.wait_for_timeout(500)
                            if not await el.is_disabled():
                                break
                        if await el.is_disabled():
                            await el.evaluate("el => el.click()")
                        else:
                            await el.click()
                    else:
                        await el.click()
                except Exception:
                    await el.click()
            elif action in ("assert", "assert_visible", "verify"):
                await el.wait_for(state="visible", timeout=8_000)
            elif action == "hover":
                await el.hover()
            elif action == "select":
                await el.select_option(value)
            elif action == "scroll":
                await el.scroll_into_view_if_needed()
            elif action in ("press", "key"):
                await el.press(value or "Enter")
            else:
                raise Exception(f"Unknown action '{action}'")

        ms = int((time.monotonic() - start) * 1000)
        return {"step_id": step_id, "action": action, "target": target, "value": value,
                "status": "passed", "error": None, "duration_ms": ms,
                "locator_used": locator_used, "strategy_used": strategy_used,
                "healed": healed_flag}

    except Exception as e:
        ms = int((time.monotonic() - start) * 1000)
        try:
            ss = f"output/screenshots/{test_id}_{step_id}_fail.png"
            await page.screenshot(path=ss)
        except Exception:
            ss = None
        return {"step_id": step_id, "action": action, "target": target, "value": value,
                "status": "failed", "error": str(e), "screenshot": ss, "duration_ms": ms,
                "locator_used": locator_used, "strategy_used": strategy_used,
                "healed": False}


# ─── Core async runner (runs in its own thread) ──────────────────────────────

async def _run_async(test: dict, headless: bool, stop_on_fail: bool,
                     on_step_done: Optional[Callable] = None) -> dict:
    from playwright.async_api import async_playwright
    from db.locator_db import create_test_run, finish_test_run

    run_id     = str(uuid.uuid4())
    test_id    = test.get("test_id", "unknown")
    url        = clean_url(test.get("url", ""))
    title      = test.get("title", "Unnamed Test")
    steps      = test.get("steps", [])
    started_at = datetime.now().isoformat()

    print(f"\n[Runner] ══════════════════════════════════")
    print(f"[Runner] {title}")
    print(f"[Runner] URL   : {url}")
    print(f"[Runner] Steps : {len(steps)}")
    print(f"[Runner] ══════════════════════════════════")

    create_test_run(run_id, test_id, url, title)

    step_results = []
    fatal_error  = None

    try:
        async with async_playwright() as pw:
            print("[Runner] Launching Chromium...")
            browser = await pw.chromium.launch(
                headless=headless,
                slow_mo=400,
                args=["--start-maximized", "--disable-infobars"],
            )
            ctx  = await browser.new_context(no_viewport=True)
            page = await ctx.new_page()
            print("[Runner] ✓ Browser opened")

            try:
                print(f"[Runner] Navigating to {url}")
                await page.goto(url, wait_until="domcontentloaded", timeout=30_000)
                await page.wait_for_timeout(1200)
                print(f"[Runner] ✓ Page: {await page.title()}")

                for i, step in enumerate(steps):
                    act = (step.get("action") or "?").upper()
                    tgt = step.get("target", "")
                    print(f"\n[Runner] Step {i+1}/{len(steps)}: [{act}] {tgt}")

                    result = await execute_step(page, step, url, test_id)
                    step_results.append(result)

                    if on_step_done:
                        on_step_done(result)

                    if result["status"] == "passed":
                        print(f"         ✅ {result['duration_ms']}ms")
                    else:
                        print(f"         ❌ {result['error']}")
                        if stop_on_fail:
                            break

                    await page.wait_for_timeout(200)

            except Exception as e:
                fatal_error = f"{type(e).__name__}: {str(e)}"
                print(f"[Runner] Error: {fatal_error}\n{tb.format_exc()}")
            finally:
                # Keep browser open longer if there were failures so user can see
                has_fail = any(s["status"] == "failed" for s in step_results)
                await page.wait_for_timeout(4000 if has_fail else 1500)
                await ctx.close()
                await browser.close()
                print("[Runner] Browser closed.")

    except Exception as e:
        fatal_error = f"{type(e).__name__}: {str(e)}\n{tb.format_exc()}"
        print(f"[Runner] Fatal:\n{fatal_error}")

    finished_at = datetime.now().isoformat()
    total  = len(step_results)
    passed = sum(1 for s in step_results if s["status"] == "passed")
    failed = total - passed

    report = {
        "run_id": run_id, "test_id": test_id, "title": title, "url": url,
        "status": "passed" if failed == 0 and not fatal_error else "failed",
        "steps_total": total, "steps_passed": passed, "steps_failed": failed,
        "locators_healed": sum(1 for s in step_results if s.get("healed")), "steps": step_results, "error": fatal_error,
        "started_at": started_at, "finished_at": finished_at,
        "duration_ms": sum(s.get("duration_ms", 0) for s in step_results),
    }

    finish_test_run(run_id=run_id, status=report["status"],
                    steps=step_results, healed=0, error=fatal_error)
    print(f"\n[Runner] {report['status'].upper()} — {passed}/{total} passed")
    return report


# ─── Public TestRunner class ─────────────────────────────────────────────────

class TestRunner:
    """
    Runs Playwright in a DEDICATED THREAD with its own ProactorEventLoop.
    This avoids the Windows SelectorEventLoop conflict with uvicorn.
    """

    def __init__(self, headless: bool = False, stop_on_fail: bool = False):
        self.headless      = headless
        self.stop_on_fail  = stop_on_fail

    async def run(self, test: dict, reharvest: bool = False,
                  on_step_done: Optional[Callable] = None) -> dict:
        """
        Called from FastAPI background task.
        Spawns a new thread with its own event loop so Playwright
        gets a fresh ProactorEventLoop regardless of uvicorn's policy.
        """
        result_holder = {}
        error_holder  = {}

        def thread_target():
            # Each thread gets its own brand-new event loop
            import sys
            loop = asyncio.new_event_loop()
            if sys.platform == "win32":
                # Force ProactorEventLoop inside this thread
                loop = asyncio.ProactorEventLoop()
            asyncio.set_event_loop(loop)
            try:
                result_holder["report"] = loop.run_until_complete(
                    _run_async(test, self.headless, self.stop_on_fail, on_step_done)
                )
            except Exception as e:
                error_holder["error"] = f"{type(e).__name__}: {str(e)}\n{tb.format_exc()}"
                print(f"[Runner Thread] Fatal: {error_holder['error']}")
            finally:
                loop.close()

        t = threading.Thread(target=thread_target, daemon=True)
        t.start()
        # Await the thread without blocking the FastAPI event loop
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(None, t.join)

        if "error" in error_holder:
            return {
                "run_id": str(uuid.uuid4()), "test_id": test.get("test_id", "?"),
                "status": "error", "error": error_holder["error"],
                "steps": [], "steps_total": 0, "steps_passed": 0, "steps_failed": 0,
            }

        return result_holder.get("report", {
            "status": "error", "error": "No result returned from thread", "steps": []
        })

    def run_sync(self, test: dict, reharvest: bool = False) -> dict:
        import sys
        loop = asyncio.ProactorEventLoop() if sys.platform == "win32" else asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            return loop.run_until_complete(
                _run_async(test, self.headless, self.stop_on_fail)
            )
        finally:
            loop.close()
