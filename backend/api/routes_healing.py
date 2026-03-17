"""
Healing Layer API Routes
Exposes endpoints for:
  - Triggering a heal on a failed locator
  - Saving/querying locator maps from DB
  - Collapsing locators after test pass
  - Viewing heal history and stats
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
import traceback

from healing.locator_store import store
from healing.self_healer import SelfHealingEngine

router = APIRouter()
healer = SelfHealingEngine()


# ─── Request Models ───────────────────────────────────────────────────────────

class SaveLocatorMapRequest(BaseModel):
    url: str
    locator_map: dict

    class Config:
        json_schema_extra = {
            "example": {
                "url": "https://example.com/login",
                "locator_map": {
                    "email_input": {
                        "description": "email input",
                        "tag": "input",
                        "type": "email",
                        "visible": True,
                        "locators": {"id": "#email", "name": "[name='email']"},
                        "primary": "#email",
                        "primary_strategy": "id",
                    }
                }
            }
        }


class HealRequest(BaseModel):
    url: str
    element_key: str
    failed_locator: str
    failed_strategy: str
    page_html: str          # Live DOM snapshot from browser
    test_id: Optional[str] = "unknown"
    step_id: Optional[str] = "unknown"

    class Config:
        json_schema_extra = {
            "example": {
                "url": "https://example.com/login",
                "element_key": "login_button",
                "failed_locator": "#login-btn",
                "failed_strategy": "id",
                "page_html": "<html>...</html>",
                "test_id": "test_abc123",
                "step_id": "step_3",
            }
        }


class CollapseRequest(BaseModel):
    url: str
    element_keys: list[str]


class PromoteRequest(BaseModel):
    url: str
    element_key: str
    locator: str
    strategy: str


# ─── POST /locators/save ──────────────────────────────────────────────────────
@router.post("/locators/save", summary="Save a full harvested locator map to DB")
async def save_locator_map(request: SaveLocatorMapRequest):
    """
    Persists a locator map (from /api/browser/harvest) into SQLite.
    Call this after every harvest to keep the DB up to date.
    """
    try:
        count = store.save_locator_map(request.url, request.locator_map)
        return {"saved": count, "url": request.url}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ─── GET /locators ────────────────────────────────────────────────────────────
@router.get("/locators", summary="Get all locators for a URL")
async def get_locators(url: str):
    """Returns all locator sets stored for a given URL."""
    try:
        return {"url": url, "elements": store.get_all_for_url(url)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ─── GET /locators/{element_key} ──────────────────────────────────────────────
@router.get("/locators/{element_key}", summary="Get locators for a specific element")
async def get_element_locator(element_key: str, url: str):
    """Returns the full locator set for a single element."""
    record = store.get_element(url, element_key)
    if not record:
        raise HTTPException(status_code=404, detail=f"Element '{element_key}' not found for {url}")
    return record


# ─── POST /heal ───────────────────────────────────────────────────────────────
@router.post("/heal", summary="Self-heal a broken locator")
async def heal_locator(request: HealRequest):
    """
    Core healing endpoint. Call this during test execution when a locator fails.

    Flow:
    1. Tries fallback chain from DB
    2. If failed → detects UI change → re-harvests
    3. If still failed → AI scans live DOM
    4. Promotes winner, logs event, returns healed locator

    Returns the new locator to use immediately in the test.
    """
    try:
        result = await healer.heal_sync(
            url=request.url,
            element_key=request.element_key,
            failed_locator=request.failed_locator,
            failed_strategy=request.failed_strategy,
            page_html=request.page_html,
            test_id=request.test_id,
            step_id=request.step_id,
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Healing failed: {str(e)}\n{traceback.format_exc()}")


# ─── POST /collapse ───────────────────────────────────────────────────────────
@router.post("/collapse", summary="Collapse non-primary locators after a test pass")
async def collapse_locators(request: CollapseRequest):
    """
    After a test run passes, mark all non-primary locators as collapsed.
    They stay in DB (archived) but won't be used in future runs.
    """
    try:
        store.collapse_all_for_run(request.url, request.element_keys)
        return {"collapsed": len(request.element_keys), "url": request.url}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ─── POST /promote ────────────────────────────────────────────────────────────
@router.post("/promote", summary="Manually promote a locator to primary")
async def promote_locator(request: PromoteRequest):
    """Manually override the primary locator for an element."""
    try:
        store.promote_locator(request.url, request.element_key, request.locator, request.strategy)
        return {"promoted": True, "element": request.element_key}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ─── GET /heal-history ────────────────────────────────────────────────────────
@router.get("/heal-history", summary="View heal event log")
async def get_heal_history(url: Optional[str] = None, test_id: Optional[str] = None):
    """Returns the log of all healing events, optionally filtered by URL or test ID."""
    return {"events": store.get_heal_history(url=url, test_id=test_id)}


# ─── GET /stats ───────────────────────────────────────────────────────────────
@router.get("/stats", summary="Healing and test run statistics")
async def get_stats():
    """Returns aggregate stats: elements tracked, heals performed, pass/fail counts."""
    return store.get_stats()


# ─── GET /runs ────────────────────────────────────────────────────────────────
@router.get("/runs", summary="Get test run history")
async def get_runs(test_id: Optional[str] = None):
    """Returns test run records with step-level results."""
    return {"runs": store.get_runs(test_id=test_id)}
