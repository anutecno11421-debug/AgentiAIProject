"""
Browser Layer API Routes
Exposes crawl, harvest, snapshot, and UI-diff endpoints.
"""
from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import Optional
import traceback

from browser.crawler import crawl_sync
from browser.harvester import harvest_sync
from browser.snapshot_manager import (
    capture_snapshot_sync,
    detect_ui_changes_sync,
    get_latest_snapshot,
    list_snapshots,
)

router = APIRouter()


# ─── Request Models ───────────────────────────────────────────────────────────

class CrawlRequest(BaseModel):
    url: str
    hint: Optional[str] = None   # e.g. "e-commerce checkout"

    class Config:
        json_schema_extra = {"example": {"url": "https://example.com", "hint": "login page"}}


class HarvestRequest(BaseModel):
    url: str
    use_cached_snapshot: bool = False  # If True, loads from last saved DOM

    class Config:
        json_schema_extra = {"example": {"url": "https://example.com/login", "use_cached_snapshot": False}}


class SnapshotRequest(BaseModel):
    url: str


class UIChangeRequest(BaseModel):
    url: str


# ─── POST /crawl ──────────────────────────────────────────────────────────────
@router.post("/crawl", summary="Crawl a URL and analyze the application")
async def crawl_url(request: CrawlRequest):
    """
    Opens URL in a real Playwright browser.
    Returns: app_type, title, routes, forms, components, screenshot path.
    """
    try:
        result = crawl_sync(request.url, request.hint)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Crawl failed: {str(e)}\n{traceback.format_exc()}")


# ─── POST /harvest ────────────────────────────────────────────────────────────
@router.post("/harvest", summary="Harvest all locators for every element on the page")
async def harvest_locators(request: HarvestRequest):
    """
    Scans every interactable element on the page.
    Returns priority-sorted locator map: id → data-testid → name → placeholder → aria-label → CSS → XPath → text.
    """
    try:
        snapshot_path = None
        if request.use_cached_snapshot:
            meta = get_latest_snapshot(request.url)
            if meta:
                snapshot_path = meta.get("html_path")

        result = harvest_sync(request.url, snapshot_path)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Harvest failed: {str(e)}\n{traceback.format_exc()}")


# ─── POST /snapshot ───────────────────────────────────────────────────────────
@router.post("/snapshot", summary="Capture and save a DOM snapshot")
async def take_snapshot(request: SnapshotRequest):
    """
    Captures a full DOM snapshot + screenshot of the URL.
    Saves to disk and indexes for future diff comparison.
    """
    try:
        return capture_snapshot_sync(request.url)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Snapshot failed: {str(e)}")


# ─── POST /diff ───────────────────────────────────────────────────────────────
@router.post("/diff", summary="Detect UI changes vs last snapshot")
async def detect_changes(request: UIChangeRequest):
    """
    Captures a fresh snapshot and diffs against the previous one.
    Returns: added/removed IDs, names, DOM size delta.
    Used by the self-healing engine to decide when to re-harvest.
    """
    try:
        return detect_ui_changes_sync(request.url)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Diff failed: {str(e)}")


# ─── GET /snapshots ───────────────────────────────────────────────────────────
@router.get("/snapshots", summary="List all saved snapshots")
async def get_snapshots(url: Optional[str] = None):
    """Returns all saved snapshot metadata, optionally filtered by URL."""
    return {"snapshots": list_snapshots(url)}


# ─── POST /crawl-and-harvest ─────────────────────────────────────────────────
@router.post("/crawl-and-harvest", summary="Full pipeline: crawl + harvest in one call")
async def crawl_and_harvest(request: CrawlRequest):
    """
    Convenience endpoint: crawls the URL for app analysis,
    then immediately harvests all locators — ready for test generation.
    """
    try:
        crawl_result = crawl_sync(request.url, request.hint)
        snapshot_path = crawl_result.get("dom_snapshot_path")
        harvest_result = harvest_sync(request.url, snapshot_path)
        return {
            "crawl": crawl_result,
            "harvest": harvest_result,
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Crawl+Harvest failed: {str(e)}\n{traceback.format_exc()}"
        )
