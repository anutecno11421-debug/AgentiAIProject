"""
Runner API — starts async runs and streams step-by-step status
"""
from fastapi import APIRouter, HTTPException, BackgroundTasks
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from typing import Optional
import traceback
import uuid

from runner.test_runner import TestRunner
from runner.report_builder import save_report, list_reports, build_html_report
from db.locator_db import get_test_runs

router = APIRouter()

# run_id → live run state dict
_active_runs: dict[str, dict] = {}


class RunTestRequest(BaseModel):
    test: dict
    reharvest: bool = False
    headless: bool = False
    stop_on_fail: bool = False


@router.post("/run-async")
async def run_test_async(request: RunTestRequest, background_tasks: BackgroundTasks):
    run_id = request.test.get("test_id") or str(uuid.uuid4())

    # Seed the run state immediately
    _active_runs[run_id] = {
        "status":      "running",
        "run_id":      run_id,
        "steps":       [],
        "steps_total": len(request.test.get("steps", [])),
        "steps_passed": 0,
        "steps_failed": 0,
        "error":       None,
    }

    async def _run():
        def on_step(result: dict):
            """Called after every step — updates live state immediately."""
            run = _active_runs[run_id]
            run["steps"].append(result)
            run["steps_passed"] = sum(1 for s in run["steps"] if s["status"] == "passed")
            run["steps_failed"] = sum(1 for s in run["steps"] if s["status"] == "failed")

        try:
            runner = TestRunner(
                headless=request.headless,
                stop_on_fail=request.stop_on_fail,
            )
            report = await runner.run(request.test, reharvest=request.reharvest, on_step_done=on_step)
            try:
                paths = save_report(report)
                report["report_paths"] = paths
            except Exception:
                pass
            _active_runs[run_id] = {**_active_runs[run_id], **report}

        except Exception as e:
            err = f"{type(e).__name__}: {str(e)}\n{traceback.format_exc()}"
            print(f"[Runner ERROR] {err}")
            _active_runs[run_id]["status"] = "error"
            _active_runs[run_id]["error"]  = err

    background_tasks.add_task(_run)
    return {"run_id": run_id, "status": "running", "message": f"Poll /api/runner/status/{run_id}"}


@router.post("/run")
async def run_test_sync(request: RunTestRequest):
    try:
        runner = TestRunner(headless=request.headless, stop_on_fail=request.stop_on_fail)
        report = await runner.run(request.test, reharvest=request.reharvest)
        paths  = save_report(report)
        report["report_paths"] = paths
        return report
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"{str(e)}\n{traceback.format_exc()}")


@router.get("/status/{run_id}")
async def get_run_status(run_id: str):
    if run_id in _active_runs:
        return _active_runs[run_id]
    runs = get_test_runs()
    for r in runs:
        if r.get("id") == run_id or r.get("test_id") == run_id:
            return r
    raise HTTPException(status_code=404, detail=f"Run '{run_id}' not found")


@router.get("/reports")
async def list_all_reports():
    return {"reports": list_reports()}


@router.get("/report/{run_id}")
async def get_report(run_id: str):
    import json
    from pathlib import Path
    path = Path(f"output/reports/{run_id}.json")
    if not path.exists():
        raise HTTPException(status_code=404, detail="Report not found")
    return json.loads(path.read_text())


@router.get("/report/{run_id}/html", response_class=HTMLResponse)
async def get_html_report(run_id: str):
    import json
    from pathlib import Path
    path = Path(f"output/reports/{run_id}.json")
    if not path.exists():
        raise HTTPException(status_code=404, detail="Report not found")
    return HTMLResponse(content=build_html_report(json.loads(path.read_text())))


@router.get("/history")
async def get_run_history(test_id: Optional[str] = None):
    return {"runs": get_test_runs(test_id=test_id)}
