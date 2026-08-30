from fastapi import APIRouter, Request, Form
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from security.passwords import verify_password
from security.validators import validate_name

import os

router = APIRouter()

templates = Jinja2Templates(directory="templates")


ADMIN_ID = os.getenv("ADMIN_USERNAME", "admin")

# Generate this hash once using hash_password("emma123")
ADMIN_PASSWORD_HASH = os.getenv("ADMIN_PASSWORD_HASH", "")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "emma123")


@router.get("/login")
async def login_page(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="login.html"
    )


@router.post("/login")
async def login(
    request: Request,
    username: str = Form(...),
    password: str = Form(...)
):

    username = username.strip()

    if not validate_name(username):
        return RedirectResponse(
            "/login",
            status_code=303
        )

    if (
        username == ADMIN_ID
        and
        (verify_password(password, ADMIN_PASSWORD_HASH) if ADMIN_PASSWORD_HASH else password == ADMIN_PASSWORD)
    ):

        request.session["logged_in"] = True
        request.session["username"] = username

        return RedirectResponse(
            "/dashboard",
            status_code=303
        )

    return RedirectResponse(
        "/login",
        status_code=303
    )


@router.get("/logout")
async def logout(request: Request):

    request.session.clear()

    return RedirectResponse(
        "/login",
        status_code=303
    )