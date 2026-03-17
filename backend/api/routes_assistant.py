"""
AI Assistant API - Proxies chat requests to Anthropic API
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List
import traceback
import os

router = APIRouter()

class Message(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    messages: List[Message]

@router.post("/chat")
async def chat(request: ChatRequest):
    try:
        from groq import Groq
        client = Groq(api_key=os.getenv("GROQ_API_KEY"))

        system = """You are an expert AI test automation assistant built into the Agentic AI Test Platform.
You help QA engineers with:
- Writing test prompts for the AI test generator
- Understanding BDD/Gherkin, Playwright, Selenium, Robot Framework, Appium
- Debugging failed test steps and locator errors  
- Explaining self-healing locators and how they work
- Fixing "element not found" errors with specific solutions
- Understanding test reports, pass/fail results, screenshots
- Record mode usage and best practices
- Writing better selectors: ID, CSS, XPath, aria-label

Be concise, practical and friendly. Use code examples when helpful.
If the user pastes an error, diagnose it and give a specific fix.
Format your response clearly with bullet points when listing items."""

        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",  # Fast model with higher limits
            messages=[
                {"role": "system", "content": system},
                *[{"role": m.role, "content": m.content} for m in request.messages]
            ],
            max_tokens=800,
            temperature=0.7,
        )
        reply = response.choices[0].message.content
        return {"reply": reply}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI error: {str(e)}\n{traceback.format_exc()}")
