"""
Test Recorder API - Records browser actions and converts to test code
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List
import uuid
import traceback
from datetime import datetime

from agent.test_generator import TestGeneratorAgent
from utils.file_saver import save_test
from models.schemas import GenerateTestRequest, TestType

router = APIRouter()
agent = TestGeneratorAgent()

# In-memory session store
_sessions: dict[str, dict] = {}


class RecordedAction(BaseModel):
    type: str           # click, type, navigate, scroll, assert
    target: str         # element description
    value: Optional[str] = None
    locator: Optional[str] = None
    timestamp: int = 0
    screenshot: Optional[str] = None
    url: Optional[str] = None


class StartSessionRequest(BaseModel):
    url: str
    test_type: str = "bdd"


class SaveActionsRequest(BaseModel):
    session_id: str
    actions: List[RecordedAction]


class GenerateFromRecordingRequest(BaseModel):
    session_id: str
    test_type: str = "bdd"
    title: Optional[str] = None


@router.post("/start")
async def start_session(req: StartSessionRequest):
    session_id = f"rec_{uuid.uuid4().hex[:8]}"
    _sessions[session_id] = {
        "session_id": session_id,
        "url": req.url,
        "test_type": req.test_type,
        "actions": [],
        "started_at": datetime.now().isoformat(),
        "status": "recording",
    }
    return {"session_id": session_id, "status": "recording", "url": req.url}


@router.post("/actions")
async def save_actions(req: SaveActionsRequest):
    if req.session_id not in _sessions:
        raise HTTPException(404, "Session not found")
    _sessions[req.session_id]["actions"] = [a.model_dump() for a in req.actions]
    return {"saved": len(req.actions)}


@router.get("/session/{session_id}")
async def get_session(session_id: str):
    if session_id not in _sessions:
        raise HTTPException(404, "Session not found")
    return _sessions[session_id]


@router.post("/generate")
async def generate_from_recording(req: GenerateFromRecordingRequest):
    if req.session_id not in _sessions:
        raise HTTPException(404, "Session not found")

    session = _sessions[req.session_id]
    actions = session.get("actions", [])
    url     = session.get("url", "")

    if not actions:
        raise HTTPException(400, "No actions recorded")

    # Build a natural language prompt from recorded actions
    lines = []
    for a in actions:
        t = a.get("type", "")
        target = a.get("target", "")
        value  = a.get("value", "")
        if t == "navigate":
            lines.append(f"Navigate to {a.get('url', url)}")
        elif t == "click":
            lines.append(f"Click on {target}")
        elif t == "type":
            lines.append(f"Type '{value}' into {target}")
        elif t == "select":
            lines.append(f"Select '{value}' from {target}")
        elif t == "scroll":
            lines.append(f"Scroll to {target}")
        elif t == "assert":
            lines.append(f"Verify {target} is visible")
        else:
            lines.append(f"{t} {target}")

    prompt = "\n".join(lines)
    title  = req.title or f"Recorded Test {datetime.now().strftime('%H:%M')}"

    try:
        test_type_map = {
            "bdd": TestType.BDD,
            "playwright_ts": TestType.PLAYWRIGHT_TS,
            "playwright_js": TestType.PLAYWRIGHT_JS,
            "selenium_java": TestType.SELENIUM_JAVA,
            "selenium_python": TestType.SELENIUM_PYTHON,
            "robot": TestType.ROBOT,
        }
        tt = test_type_map.get(req.test_type, TestType.BDD)

        gen_request = GenerateTestRequest(
            url=url, prompt=prompt, test_type=tt, save_to_file=True
        )
        test = agent.generate_tests(gen_request)
        saved_path = save_test(test)
        test.file_path = saved_path

        _sessions[req.session_id]["status"]    = "generated"
        _sessions[req.session_id]["test_id"]   = test.test_id
        _sessions[req.session_id]["file_path"] = saved_path

        result = test.model_dump()
        result["recorded_actions"] = actions
        return result

    except Exception as e:
        raise HTTPException(500, f"Generation failed: {str(e)}\n{traceback.format_exc()}")


@router.delete("/session/{session_id}")
async def delete_session(session_id: str):
    _sessions.pop(session_id, None)
    return {"deleted": session_id}
