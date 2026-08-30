from fastapi import APIRouter, Request, Form
from datetime import date
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from services.appointment_service import AppointmentService
from services.service_service import ServiceService
from services.staff_service import StaffService


router = APIRouter()


templates = Jinja2Templates(

    directory="templates"

)


appointment_service = AppointmentService()

service_service = ServiceService()

staff_service = StaffService()


BUSINESS_ID = "demo-business"


# ==================================================
# APPOINTMENTS PAGE
# ==================================================

@router.get("/appointments")
async def appointments_page(

    request: Request

):

    appointments = (

        appointment_service.get_appointments(

            BUSINESS_ID

        )

    )


    services = (

        service_service.get_services(

            BUSINESS_ID

        )

    )


    staff = (

        staff_service.get_staff(

            BUSINESS_ID

        )

    )


    # ==================================================
    # STATISTICS
    # ==================================================

    today = date.today().isoformat()


    today_appointments = [

        appointment

        for appointment in appointments

        if appointment.get(
            "appointment_date"
        ) == today

    ]


    confirmed_count = sum(

        1

        for appointment in appointments

        if appointment.get(
            "status_name"
        ) == "Confirmed"

    )


    pending_count = sum(

        1

        for appointment in appointments

        if appointment.get(
            "status_name"
        ) == "Pending"

    )


    completed_count = sum(

        1

        for appointment in appointments

        if appointment.get(
            "status_name"
        ) == "Completed"

    )


    return templates.TemplateResponse(

        request=request,

        name="pages/appointments.html",

        context={

            "request": request,

            "appointments": appointments,

            "services": services,

            "staff": staff,

            "today_appointments":
                len(today_appointments),

            "confirmed_count":
                confirmed_count,

            "pending_count":
                pending_count,

            "completed_count":
                completed_count

        }

    )


# ==================================================
# BOOK APPOINTMENT
# ==================================================

@router.post("/appointments/book")
async def book_appointment(

    full_name: str = Form(...),

    phone: str = Form(""),

    email: str = Form(""),

    service_name: str = Form(...),

    staff_id: str = Form("unassigned"),

    appointment_date: str = Form(...),

    start_time: str = Form(...),

    notes: str = Form("")

):

    appointment_service.book_appointment(

        business_id=BUSINESS_ID,

        full_name=full_name,

        phone=phone,

        email=email,

        service_name=service_name,

        appointment_date=appointment_date,

        start_time=start_time,

        staff_id=staff_id,

        notes=notes

    )


    return RedirectResponse(

        url="/appointments",

        status_code=303

    )


# ==================================================
# UPDATE APPOINTMENT STATUS
# ==================================================

@router.post("/appointments/status")
async def update_appointment_status(

    appointment_id: str = Form(...),

    status: str = Form(...)

):

    print()
    print(
        "===================================="
    )

    print(
        "STATUS UPDATE REQUEST"
    )

    print(
        "Appointment ID:",
        appointment_id
    )

    print(
        "New Status:",
        status
    )

    print(
        "===================================="
    )


    try:

        appointment_service.update_appointment_status(

            business_id=BUSINESS_ID,

            appointment_id=appointment_id,

            status=status

        )


    except Exception as e:

        print()
        print(
            "STATUS UPDATE ERROR:"
        )

        print(
            repr(e)
        )

        print()


    return RedirectResponse(

        url="/appointments",

        status_code=303

    )