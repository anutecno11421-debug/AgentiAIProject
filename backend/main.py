"""
Agentic AI Test Platform - Main FastAPI Entry Point
"""
# ── Windows fix: Playwright needs ProactorEventLoop (not SelectorEventLoop)
import sys, asyncio
if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

# ── Load .env FIRST — before any other imports ────────────────────────────────
from pathlib import Path
from dotenv import load_dotenv
load_dotenv(dotenv_path=Path(__file__).parent / ".env")
# ─────────────────────────────────────────────────────────────────────────────

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, HTMLResponse
import uvicorn
import os

from api.routes import router as agent_router
from api.routes_report import router as report_router
from api.routes_browser import router as browser_router
from api.routes_healing import router as healing_router
from api.routes_runner import router as runner_router
from api.routes_recorder import router as recorder_router
from api.routes_assistant import router as assistant_router

app = FastAPI(
    title="Agentic AI Test Platform",
    description="One-click AI-powered test generation with self-healing locators",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve screenshots/videos as static files
import os
os.makedirs("output/screenshots", exist_ok=True)
app.mount("/output", StaticFiles(directory="output"), name="output")

app.include_router(agent_router, prefix="/api/agent", tags=["Agent"])
app.include_router(browser_router, prefix="/api/browser", tags=["Browser"])
app.include_router(healing_router, prefix="/api/healing", tags=["Self-Healing"])
app.include_router(runner_router, prefix="/api/runner", tags=["Test Runner"])
app.include_router(recorder_router, prefix="/api/recorder", tags=["Recorder"])
app.include_router(assistant_router, prefix="/api/assistant", tags=["Assistant"])
app.include_router(report_router, prefix="/api/reports", tags=["Reports"])


@app.get("/")
def root():
    return {"status": "running", "platform": "Agentic AI Test Platform v1.0", "viewer": "http://localhost:8000/viewer"}


@app.get("/viewer", response_class=HTMLResponse, include_in_schema=False)
def viewer():
    """Serve the step viewer + file browser + reports HTML page."""
    html_path = Path(__file__).parent / "viewer.html"
    if not html_path.exists():
        raise HTTPException(status_code=404, detail="viewer.html not found")
    return HTMLResponse(content=html_path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=False, loop="asyncio")
