from fastapi import APIRouter, Request, Form
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
import json
from pathlib import Path
from services.service_service import ServiceService

router = APIRouter()
templates = Jinja2Templates(directory="templates")
PROFILE = Path("business/profiles/default.json")
BUSINESS_ID = "demo-business"
service_service = ServiceService()

def load_business():
    if PROFILE.exists():
        with open(PROFILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    else:
        data = {}
    data.setdefault("name", "Emma Demo Business")
    data.setdefault("industry", "Hair Salon")
    data.setdefault("timezone", "Asia/Kolkata")
    data.setdefault("working_hours", "Monday-Saturday, 9:00 AM - 7:00 PM")
    data.setdefault("ai", {"model":"gemma3:1b","personality":"You are Emma, a professional AI receptionist. Be warm, natural, intelligent, helpful, and never invent business information."})
    return data

def save_business(data):
    PROFILE.parent.mkdir(parents=True, exist_ok=True)
    with open(PROFILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)

def get_live_services():
    try:
        return service_service.get_services(BUSINESS_ID) or []
    except Exception as exc:
        print("SETTINGS SERVICE ERROR:", repr(exc))
        return []

@router.get("/settings")
async def settings(request: Request):
    return templates.TemplateResponse(request=request, name="settings.html", context={"business":load_business(), "services":get_live_services()})

@router.post("/settings")
async def update_settings(name: str = Form(...), industry: str = Form(...), timezone: str = Form(...), working_hours: str = Form(...)):
    business=load_business()
    business["name"]=name.strip(); business["industry"]=industry.strip(); business["timezone"]=timezone.strip(); business["working_hours"]=working_hours.strip()
    business.pop("services", None)
    save_business(business)
    return RedirectResponse("/settings", status_code=303)
