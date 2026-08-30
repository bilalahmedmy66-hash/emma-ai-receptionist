from pathlib import Path

from fastapi import APIRouter, Request
from fastapi.responses import FileResponse


router = APIRouter()

AI_HTML = Path(__file__).resolve().parent.parent / "templates" / "ai.html"


@router.get("/ai")
async def ai_page(request: Request):
    return FileResponse(AI_HTML)
