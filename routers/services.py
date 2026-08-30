from fastapi import APIRouter, Request, Form
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from services.service_service import ServiceService

router = APIRouter()

templates = Jinja2Templates(directory="templates")

service_service = ServiceService()


# ---------------------------------------
# List Services
# ---------------------------------------

@router.get("/services")
async def services_page(request: Request):

    business_id = "demo-business"

    services = service_service.get_services(
        business_id
    )

    return templates.TemplateResponse(
        request=request,
        name="services.html",
        context={
            "services": services,
            "editing": False
        }
    )


# ---------------------------------------
# Edit Page
# ---------------------------------------

@router.get("/services/edit/{service_id}")
async def edit_service(
    request: Request,
    service_id: str
):

    business_id = "demo-business"

    service = service_service.get_service(
        service_id,
        business_id
    )

    services = service_service.get_services(
        business_id
    )

    return templates.TemplateResponse(
        request=request,
        name="services.html",
        context={
            "services": services,
            "editing": True,
            "service": service
        }
    )


# ---------------------------------------
# Add Service
# ---------------------------------------

@router.post("/services/add")
async def add_service(
    request: Request,
    name: str = Form(...),
    price: float = Form(...),
    duration: int = Form(...),
    description: str = Form("")
):

    business_id = "demo-business"

    try:

        service_service.create_service(
            business_id,
            name,
            price,
            duration,
            description
        )

    except ValueError as e:

        print(e)

    return RedirectResponse(
        url="/services",
        status_code=303
    )


# ---------------------------------------
# Update Service
# ---------------------------------------

@router.post("/services/update/{service_id}")
async def update_service(
    request: Request,
    service_id: str,
    name: str = Form(...),
    price: float = Form(...),
    duration: int = Form(...),
    description: str = Form("")
):

    business_id = "demo-business"

    try:

        service_service.update_service(
            service_id,
            business_id,
            name,
            price,
            duration,
            description
        )

    except ValueError as e:

        print(e)

    return RedirectResponse(
        url="/services",
        status_code=303
    )


# ---------------------------------------
# Delete Service
# ---------------------------------------

@router.post("/services/delete/{service_id}")
async def delete_service(
    request: Request,
    service_id: str
):

    business_id = "demo-business"

    service_service.delete_service(
        service_id,
        business_id
    )

    return RedirectResponse(
        url="/services",
        status_code=303
    )