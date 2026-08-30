from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse
from business.loader import load_business
from services.service_service import ServiceService
from services.staff_service import StaffService

service_service = ServiceService()
staff_service = StaffService()
BUSINESS_ID = "demo-business"

router = APIRouter()

templates = Jinja2Templates(directory="templates")


@router.get("/")
async def home(request: Request):
    return RedirectResponse(url="/overview", status_code=302)


@router.get("/landing")
async def landing(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="landing.html",
        context={"request": request},
    )


@router.get("/pricing")
async def pricing(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="pricing.html",
        context={"request": request},
    )


@router.get("/features")
async def features(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="features.html",
        context={"request": request},
    )


@router.get("/demo")
async def demo(request: Request):
    # The previous build referenced a deleted demo.html template.
    # Keep the public demo URL working by serving the existing landing page.
    return templates.TemplateResponse(
        request=request,
        name="landing.html",
        context={"request": request},
    )

@router.get("/receptionist")
async def receptionist(request: Request):
    """Public customer-facing AI receptionist experience."""
    try:
        business = load_business()
    except Exception:
        business = {}
    try:
        services = service_service.get_services(BUSINESS_ID)
    except Exception:
        services = []
    try:
        staff = staff_service.get_staff(BUSINESS_ID)
    except Exception:
        staff = []
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"request": request, "business": business, "services": services, "staff": staff},
    )
