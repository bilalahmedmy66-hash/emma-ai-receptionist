from fastapi import FastAPI, Request, Form, Body
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import StreamingResponse, RedirectResponse
from starlette.middleware.sessions import SessionMiddleware

from routers.website import router as website_router
from routers.auth import router as auth_router
from routers.chat import router as chat_router
from routers.settings import router as settings_router
from routers.staff import router as staff_router
from routers.services import router as services_router
from routers.clients import router as clients_router
from routers.appointments import router as appointments_router
from routers.finance import router as finance_router

from database.db import conn, cursor
from database.init_db import initialize_database


from security.auth_guard import require_login
from security.middleware import SecurityMiddleware

from dotenv import load_dotenv
from routers.overview import router as overview_router
from routers.workspace import router as workspace_router
from routers.dashboard import router as dashboard_router

import os
import sqlite3
import csv
import io


load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
SESSION_SECRET = os.getenv("SESSION_SECRET")
DEBUG = os.getenv("DEBUG", "False").lower() == "true"
OLLAMA_HOST = os.getenv("OLLAMA_HOST")

app = FastAPI()

app.mount(
    "/static",
    StaticFiles(directory="static"),
    name="static"
)

initialize_database()

app.include_router(workspace_router)
app.include_router(overview_router)
app.include_router(chat_router)
app.include_router(website_router)
app.include_router(auth_router)
app.include_router(dashboard_router)
app.include_router(settings_router)
app.include_router(staff_router)
app.include_router(services_router)
app.include_router(clients_router)
app.include_router(appointments_router)
app.include_router(finance_router)

app.add_middleware(
    SecurityMiddleware
)

app.add_middleware(
    SessionMiddleware,
    secret_key=SESSION_SECRET or SECRET_KEY or "emma-secret-key",
    same_site="lax",
    https_only=False,
    max_age=60 * 60 * 8,
)
templates = Jinja2Templates(
directory="templates"
)

ADMIN_ID="admin"
ADMIN_PASSWORD="emma123"


@app.post("/status/{id}/{status}")
async def update_status(
id:int,
status:str
):

    cursor.execute(

    """

    UPDATE appointments

    SET status=?

    WHERE id=?

    """,

    (
    status,
    id
    )

    )

    conn.commit()

    return {"ok":True}



@app.post("/delete/{id}")
async def delete(
id:int
):

    cursor.execute(
    "DELETE FROM appointments WHERE id=?",
    (id,)
    )

    conn.commit()

    return {"ok":True}



@app.get("/search_client/{q}")
async def search_client(
q:str
):

    cursor.execute(

    """

    SELECT *

    FROM clients

    WHERE name LIKE ?

    """,

    (
    f"%{q}%",
    )

    )

    return {

    "clients":

    cursor.fetchall()

    }
# =========================
# STAFF
# =========================

cursor.execute("""

CREATE TABLE IF NOT EXISTS staff(

id INTEGER PRIMARY KEY AUTOINCREMENT,

name TEXT,

role TEXT,

calendar TEXT

)

""")

conn.commit()


@app.get("/staff")
async def get_staff():

    cursor.execute(
    "SELECT * FROM staff"
    )

    return {

    "staff":

    cursor.fetchall()

    }



@app.post("/staff")
async def add_staff(
data:dict
):

    cursor.execute(

    """

    INSERT INTO staff(

    name,

    role,

    calendar

    )

    VALUES(
    ?,?,?
    )

    """,

    (

    data["name"],

    data["role"],

    data["calendar"]

    )

    )

    conn.commit()

    return {
    "ok":True
    }


# =========================
# AI MEMORY
# =========================

def build_memory(
phone
):

    cursor.execute(

    """

    SELECT

    visits,

    vip,

    last_service

    FROM clients

    WHERE phone=?

    """,

    (
    phone,
    )

    )

    x=cursor.fetchone()

    if not x:

        return ""

    return f"""

Returning client

Visits:
{x[0]}

VIP:
{x[1]}

Last:
{x[2]}

"""
@app.post("/book_demo")
async def book_demo(
data:dict=Body(...)
):

    cursor.execute(

    """

    INSERT INTO demo_requests(

    name,

    business,

    email,

    phone

    )

    VALUES(
    ?,?,?,?
    )

    """,

    (

    data["name"],

    data["business"],

    data["email"],

    data["phone"]

    )

    )

    conn.commit()

    return {

    "ok":True

    }



@app.get("/admin")
async def admin(request: Request):

    if not request.session.get("logged_in"):
        return RedirectResponse(
            "/login",
            status_code=303
        )

    search = request.query_params.get("search", "")
    if search:

        cursor.execute(
        """
        SELECT *
        FROM demo_requests
        WHERE
        name LIKE ?
        OR business LIKE ?
        OR email LIKE ?
        OR phone LIKE ?
        ORDER BY id DESC
        """,
        (
            f"%{search}%",
            f"%{search}%",
            f"%{search}%",
            f"%{search}%"
        )
        )

    else:

        cursor.execute(
        """
        SELECT *
        FROM demo_requests
        ORDER BY id DESC
        """
        )

    leads = cursor.fetchall()

    total_leads = len(leads)

    demo_scheduled = len(
    [x for x in leads if x[5] == "Demo Scheduled"]
    )

    trials = len(
        [x for x in leads if x[5] == "Trial"]
    )

    customers = len(
        [x for x in leads if x[5] == "Customer"]
    )

    revenue = customers * 199

    return templates.TemplateResponse(
        request=request,
        name="admin.html",
        context={
            "request": request,
            "leads": leads,
            "total_leads": total_leads,
            "demo_scheduled": demo_scheduled,
            "trials": trials,
            "customers": customers,
            "revenue": revenue
        }
    )
@app.post("/lead_status/{lead_id}/{status}")
async def update_lead_status(
lead_id:int,
status:str
):

    cursor.execute(
    """
    UPDATE demo_requests
    SET status=?
    WHERE id=?
    """,
    (
        status,
        lead_id
    )
    )

    conn.commit()

    return {
        "success":True
    }
@app.get("/export_leads")
async def export_leads():

    cursor.execute(
    """
    SELECT *
    FROM demo_requests
    ORDER BY id DESC
    """
    )

    leads = cursor.fetchall()

    output = io.StringIO()

    writer = csv.writer(output)

    writer.writerow([
        "Name",
        "Business",
        "Email",
        "Phone",
        "Status"
    ])

    for lead in leads:

        writer.writerow([
            lead[1],
            lead[2],
            lead[3],
            lead[4],
            lead[5]
        ])

    output.seek(0)

    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={
            "Content-Disposition":
            "attachment; filename=leads.csv"
        }
    )
@app.post("/save_note/{lead_id}")
async def save_note(
    lead_id: int,
    note: str = Form(...)
):

    cursor.execute(
    """
    UPDATE demo_requests
    SET notes = ?
    WHERE id = ?
    """,
    (
        note,
        lead_id
    )
    )

    conn.commit()

    return {
        "success": True
}
@app.get("/lead/{lead_id}")
async def lead_profile(
    request: Request,
    lead_id: int
):

    if not request.session.get("logged_in"):
        return RedirectResponse(
            "/login",
            status_code=303
        )

    cursor.execute(
    """
    SELECT *
    FROM demo_requests
    WHERE id = ?
    """,
    (lead_id,)
    )

    lead = cursor.fetchone()

    return templates.TemplateResponse(
        request=request,
        name="lead.html",
        context={
            "request": request,
            "lead": lead
        }
    )


# ==========================================================
# EMMA AI FINAL CHAT ENDPOINT
# This endpoint is intentionally separate from the legacy /chat route.
# ==========================================================

@app.post("/emma-ai-chat")
async def emma_ai_chat(data: dict = Body(...)):
    message = str(data.get("message", "")).strip()

    if not message:
        return {"reply": "How can I help you?"}

    # Build live business context from the existing database.
    context_parts = []

    try:
        cursor.execute("SELECT COUNT(*) FROM clients")
        context_parts.append(f"Current active client records: {cursor.fetchone()[0]}")
    except Exception:
        pass

    try:
        cursor.execute("SELECT COUNT(*) FROM appointments_v2")
        context_parts.append(f"Total appointments: {cursor.fetchone()[0]}")
    except Exception:
        try:
            cursor.execute("SELECT COUNT(*) FROM appointments")
            context_parts.append(f"Total appointments: {cursor.fetchone()[0]}")
        except Exception:
            pass

    try:
        services = list_services()
        if services:
            context_parts.append("Configured services: " + ", ".join(services))
    except Exception:
        pass

    business_context = "\n".join(context_parts)

    prompt = f"""
You are Emma, the AI Business Assistant for a med spa.

You are connected to the business database. Answer the user's actual question.
Do NOT start a booking flow unless the user explicitly asks to book an appointment.
Do NOT ask for an email, phone number, name, date, or time for a normal business question.
Never invent database numbers. If a number is not available in the context, say you don't have that information.

LIVE BUSINESS DATA:
{business_context}

USER:
{message}

Give a direct, useful answer. Keep it concise and professional.
"""

    try:
        reply = ask_ai(prompt)
    except Exception as e:
        print("EMMA AI ERROR:", repr(e))
        return {"reply": "I'm having trouble connecting to the AI service right now. Please try again in a moment."}

    return {"reply": reply}
