"""
FastAPI Routes - AI Agent Endpoints
"""
from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import Optional
import traceback

from agent.test_generator import TestGeneratorAgent
from models.schemas import (
    AnalyzeAppRequest, GenerateTestRequest, HealLocatorRequest,
    GeneratedTest, AppAnalysis, HealResult, AppType
)
from utils.file_saver import save_test, list_saved_tests, read_file, get_index

router = APIRouter()
agent = TestGeneratorAgent()


# ─── POST /analyze ───────────────────────────────────────────────────────────
@router.post("/analyze", response_model=AppAnalysis, summary="Analyze a web application")
async def analyze_application(request: AnalyzeAppRequest):
    """
    Opens the URL (via Playwright in production), captures DOM,
    and returns a full app analysis: type, routes, forms, components.

    NOTE: In this layer, DOM snapshot is simulated.
    Wire up to browser_crawler.py for real browser capture.
    """
    try:
        # In production: dom_snapshot = await browser_crawler.capture(request.url)
        # For this agent layer, we ask the LLM to reason from URL + hint alone
        simulated_snapshot = f"<html><head><title>App at {request.url}</title></head><body><!-- DOM captured by Playwright --></body></html>"

        result = agent.analyze_app(
            url=request.url,
            dom_snapshot=simulated_snapshot,
            hint=request.description,
        )

        return AppAnalysis(
            url=request.url,
            app_type=AppType(result.get("app_type", "unknown")),
            title=result.get("title"),
            routes=result.get("routes", []),
            components=result.get("components", []),
            forms=result.get("forms", []),
            summary=result.get("summary", ""),
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}\n{traceback.format_exc()}")


# ─── POST /generate ──────────────────────────────────────────────────────────
@router.post("/generate", response_model=GeneratedTest, summary="Generate test cases from a prompt")
async def generate_test(request: GenerateTestRequest, background_tasks: BackgroundTasks):
    """
    Core endpoint: takes a URL + natural language prompt,
    returns structured test steps + BDD feature file or spec file.
    Automatically saves to disk if save_to_file=True.
    """
    try:
        test = agent.generate_tests(request)

        if request.save_to_file:
            saved_path = save_test(test)
            test.file_path = saved_path
            # step_defs_path is set directly on test by save_test() for BDD
            print(f"[Routes] test_type={test.test_type}, step_defs_path={test.step_defs_path}")

        # Return as dict so step_defs_path is always included
        result = test.model_dump()
        print(f"[Routes] Returning step_defs_path={result.get('step_defs_path')}")
        return result

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Generation failed: {str(e)}\n{traceback.format_exc()}")


# ─── POST /heal ──────────────────────────────────────────────────────────────
@router.post("/heal", response_model=HealResult, summary="Self-heal a broken locator")
async def heal_locator(request: HealLocatorRequest):
    """
    When a locator fails during test execution, call this endpoint.
    The agent scans the live DOM snapshot and returns the healed locator.
    """
    try:
        result = agent.heal_locator(
            element_description=request.element_description,
            failed_locator=request.failed_locator,
            failed_strategy=request.failed_strategy.value,
            page_snapshot=request.page_snapshot,
        )
        return HealResult(**result)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Healing failed: {str(e)}")


# ─── POST /clarify ───────────────────────────────────────────────────────────
@router.post("/clarify", response_model=GeneratedTest, summary="Re-generate with clarifications")
async def clarify_and_regenerate(
    original_request: GenerateTestRequest,
    answers: dict,
):
    """
    After the agent asks clarifying questions, submit answers here
    to get an improved, fully-specified test.
    answers = {"Clarifying Q1": "Your answer", ...}
    """
    try:
        test = agent.clarify_and_regenerate(original_request, answers)
        if original_request.save_to_file:
            test.file_path = save_test(test)
        return test
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ─── GET /files ───────────────────────────────────────────────────────────────
@router.get("/files", summary="List all saved test files")
async def list_files():
    """Returns all generated test files with metadata."""
    return {"files": list_saved_tests()}


# ─── GET /index ───────────────────────────────────────────────────────────────
@router.get("/index", summary="Master index of all generated tests")
async def get_test_index():
    """Returns the master index with every generated test, its steps file and test file."""
    return {"tests": get_index()}


# ─── GET /file-content ────────────────────────────────────────────────────────
@router.get("/file-content", summary="Read content of any saved file")
async def read_file_content(path: str):
    """
    Returns the raw text content of a saved file.
    Pass the full path returned by /files or /index.
    """
    try:
        content = read_file(path)
        suffix = path.split(".")[-1]
        return {"path": path, "content": content, "type": suffix}
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ─── GET /steps ───────────────────────────────────────────────────────────────
@router.get("/steps", summary="View steps for a test by searching the index")
async def get_steps(test_id: str):
    import json
    index = get_index()
    entry = next((t for t in index if t.get("test_id") == test_id), None)
    if not entry:
        raise HTTPException(status_code=404, detail=f"Test '{test_id}' not found in index")
    try:
        content = read_file(entry["steps_file"])
        data = json.loads(content)
        # Always attach step_defs_path so UI can find it
        data["step_defs_path"] = entry.get("step_defs_file")
        return data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
