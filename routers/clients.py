from fastapi import APIRouter, Request, Form
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from services.client_service import ClientService

router = APIRouter()

templates = Jinja2Templates(directory="templates")

client_service = ClientService()

BUSINESS_ID = "demo-business"


# ---------------------------------------
# List Clients
# ---------------------------------------

@router.get("/clients")
async def clients_page(request: Request):

    clients = client_service.get_clients(BUSINESS_ID)

    return templates.TemplateResponse(
        request=request,
        name="pages/clients.html",
        context={
            "request": request,
            "clients": clients
        }
    )


# ---------------------------------------
# New Client Page
# ---------------------------------------

@router.get("/clients/new")
async def new_client(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="pages/client_form.html",
        context={
            "request": request,
            "editing": False,
            "client": {}
        }
    )


# ---------------------------------------
# Edit Client Page
# ---------------------------------------

@router.get("/clients/edit/{client_id}")
async def edit_client(
    request: Request,
    client_id: str
):

    client = client_service.get_client(
        client_id,
        BUSINESS_ID
    )

    return templates.TemplateResponse(
        request=request,
        name="pages/client_form.html",
        context={
            "request": request,
            "editing": True,
            "client": client
        }
    )


# ---------------------------------------
# Add Client
# ---------------------------------------

@router.post("/clients/add")
async def add_client(
    full_name: str = Form(...),
    phone: str = Form(""),
    email: str = Form(""),
    address: str = Form(""),
    notes: str = Form("")
):

    client_service.create_client(
        BUSINESS_ID,
        full_name,
        phone,
        email,
        address,
        notes
    )

    return RedirectResponse(
        "/clients",
        status_code=303
    )


# ---------------------------------------
# Update Client
# ---------------------------------------

@router.post("/clients/update/{client_id}")
async def update_client(
    client_id: str,
    full_name: str = Form(...),
    phone: str = Form(""),
    email: str = Form(""),
    address: str = Form(""),
    notes: str = Form("")
):

    client_service.update_client(
        client_id,
        BUSINESS_ID,
        full_name,
        phone,
        email,
        address,
        notes
    )

    return RedirectResponse(
        "/clients",
        status_code=303
    )


# ---------------------------------------
# Delete Client
# ---------------------------------------

@router.post("/clients/delete/{client_id}")
async def delete_client(
    client_id: str
):

    client_service.delete_client(
        client_id,
        BUSINESS_ID
    )

    return RedirectResponse(
        "/clients",
        status_code=303
    )