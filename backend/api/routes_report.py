"""
Report Routes - Test run results and healing logs
"""
from fastapi import APIRouter
from datetime import datetime
import json
from pathlib import Path

router = APIRouter()
REPORTS_FILE = Path("output/reports.json")


def load_reports() -> list:
    if REPORTS_FILE.exists():
        return json.loads(REPORTS_FILE.read_text())
    return []


def save_report(report: dict):
    reports = load_reports()
    reports.append(report)
    REPORTS_FILE.parent.mkdir(parents=True, exist_ok=True)
    REPORTS_FILE.write_text(json.dumps(reports, indent=2))


@router.get("/", summary="Get all test run reports")
async def get_reports():
    return {"reports": load_reports()}


@router.post("/save", summary="Save a test run report")
async def save_run_report(report: dict):
    report["saved_at"] = datetime.now().isoformat()
    save_report(report)
    return {"status": "saved"}


@router.get("/summary", summary="Summary stats across all runs")
async def get_summary():
    reports = load_reports()
    total = len(reports)
    passed = sum(1 for r in reports if r.get("status") == "passed")
    healed = sum(r.get("locators_healed", 0) for r in reports)
    return {
        "total_runs": total,
        "passed": passed,
        "failed": total - passed,
        "total_locators_healed": healed,
    }
