from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates

from services.overview_service import OverviewService

router = APIRouter()

templates = Jinja2Templates(directory="templates")

overview_service = OverviewService()


@router.get("/overview")
async def overview(request: Request):

    business_id = "demo-business"

    overview = overview_service.get_overview(business_id)

    return templates.TemplateResponse(
        request=request,
        name="pages/overview.html",
        context={
            "request": request,
            "overview": overview,
        },
    )