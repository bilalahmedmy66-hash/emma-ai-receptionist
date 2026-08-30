from fastapi import APIRouter, Request, Form
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from services.staff_service import StaffService

router = APIRouter()

templates = Jinja2Templates(directory="templates")

staff_service = StaffService()


# -----------------------------------------
# Staff Page
# -----------------------------------------

@router.get("/staff")
async def staff_page(request: Request):

    business_id = "demo-business"

    staff = staff_service.get_staff(
        business_id
    )

    return templates.TemplateResponse(
        request=request,
        name="staff.html",
        context={
            "staff": staff
        }
    )


# -----------------------------------------
# Add Staff
# -----------------------------------------

@router.post("/staff/add")
async def add_staff(

    request: Request,

    name: str = Form(...),

    role: str = Form(...),

    services: str = Form(...),

    start_time: str = Form(...),

    end_time: str = Form(...)

):

    business_id = "demo-business"

    try:

        staff_service.create_staff(

            business_id,

            name,

            role,

            services,

            start_time,

            end_time

        )

    except ValueError as e:

        print(e)

    return RedirectResponse(

        "/staff",

        status_code=303

    )


# -----------------------------------------
# Delete Staff
# -----------------------------------------

@router.post("/staff/delete/{staff_id}")
async def delete_staff(

    request: Request,

    staff_id: str

):

    business_id = "demo-business"

    staff_service.delete_staff(

        staff_id,

        business_id

    )

    return RedirectResponse(

        "/staff",

        status_code=303

    )