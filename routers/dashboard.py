from datetime import date
from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse

from database.db import get_connection

router = APIRouter()

templates = Jinja2Templates(directory="templates")

BUSINESS_ID = "demo-business"


def require_login(request: Request):
    if not request.session.get("logged_in"):
        return RedirectResponse("/login", status_code=303)
    return None


def _table_columns(conn, table_name: str):
    rows = conn.execute(f"PRAGMA table_info({table_name})").fetchall()
    return {row[1] for row in rows}


def _service_price_sql(conn):
    """Return a safe SQL expression for service price."""
    columns = _table_columns(conn, "services")
    if "price" in columns:
        return "COALESCE(s.price, 0)"
    return "0"


# ==========================================================
# DASHBOARD
# ==========================================================

@router.get("/dashboard")
async def dashboard(request: Request):
    redirect = require_login(request)
    if redirect:
        return redirect

    conn = get_connection()
    try:
        cursor = conn.cursor()
        today = date.today().isoformat()

        cursor.execute("""
            SELECT
                a.*,
                c.full_name AS client_name,
                s.name AS service_name,
                st.name AS staff_name,
                aps.status_name AS status_name
            FROM appointments_v2 a
            LEFT JOIN clients c ON c.client_id = a.client_id
            LEFT JOIN services s ON s.service_id = a.service_id
            LEFT JOIN staff st ON st.staff_id = a.staff_id
            LEFT JOIN appointment_status aps ON aps.id = a.status_id
            WHERE a.business_id = ?
            ORDER BY a.appointment_date DESC, a.start_time ASC
            LIMIT 100
        """, (BUSINESS_ID,))
        appointments = cursor.fetchall()

        cursor.execute("""
            SELECT *
            FROM clients
            WHERE business_id = ?
            ORDER BY full_name ASC
            LIMIT 100
        """, (BUSINESS_ID,))
        clients = cursor.fetchall()

        cursor.execute("""
            SELECT *
            FROM staff
            WHERE business_id = ? AND active = 1
            ORDER BY name ASC
        """, (BUSINESS_ID,))
        staff = cursor.fetchall()

        cursor.execute("""
            SELECT *
            FROM services
            WHERE business_id = ? AND active = 1
            ORDER BY name ASC
        """, (BUSINESS_ID,))
        services = cursor.fetchall()

        cursor.execute("""
            SELECT COUNT(*)
            FROM appointments_v2
            WHERE business_id = ? AND appointment_date = ?
        """, (BUSINESS_ID, today))
        today_appointments = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(*)
            FROM appointments_v2
            WHERE business_id = ?
        """, (BUSINESS_ID,))
        total_appointments = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(*)
            FROM appointments_v2
            WHERE business_id = ? AND status_id = 1
        """, (BUSINESS_ID,))
        pending_count = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(*)
            FROM appointments_v2
            WHERE business_id = ? AND status_id = 2
        """, (BUSINESS_ID,))
        confirmed_count = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(*)
            FROM appointments_v2
            WHERE business_id = ? AND status_id = 5
        """, (BUSINESS_ID,))
        completed_count = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(*)
            FROM clients
            WHERE business_id = ? AND active = 1
        """, (BUSINESS_ID,))
        total_clients = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(*)
            FROM (
                SELECT client_id
                FROM appointments_v2
                WHERE business_id = ?
                GROUP BY client_id
                HAVING COUNT(*) > 1
            )
        """, (BUSINESS_ID,))
        returning_clients = cursor.fetchone()[0]

        returning_percentage = (
            round((returning_clients / total_clients) * 100, 1)
            if total_clients else 0
        )

        price_sql = _service_price_sql(conn)
        cursor.execute(f"""
            SELECT COALESCE(SUM({price_sql}), 0)
            FROM appointments_v2 a
            LEFT JOIN services s ON s.service_id = a.service_id
            WHERE a.business_id = ? AND a.status_id = 5
        """, (BUSINESS_ID,))
        revenue = cursor.fetchone()[0] or 0

        cursor.execute("""
            SELECT s.name, COUNT(*) AS appointment_count
            FROM appointments_v2 a
            LEFT JOIN services s ON s.service_id = a.service_id
            WHERE a.business_id = ?
            GROUP BY a.service_id
            ORDER BY appointment_count DESC
            LIMIT 1
        """, (BUSINESS_ID,))
        top_service_row = cursor.fetchone()
        top_service = top_service_row[0] if top_service_row else "None"

        cursor.execute("""
            SELECT
                a.appointment_id,
                a.appointment_date,
                a.start_time,
                a.end_time,
                c.full_name AS client_name,
                s.name AS service_name,
                st.name AS staff_name,
                aps.status_name AS status_name
            FROM appointments_v2 a
            LEFT JOIN clients c ON c.client_id = a.client_id
            LEFT JOIN services s ON s.service_id = a.service_id
            LEFT JOIN staff st ON st.staff_id = a.staff_id
            LEFT JOIN appointment_status aps ON aps.id = a.status_id
            WHERE a.business_id = ? AND a.appointment_date >= ?
            ORDER BY a.appointment_date ASC, a.start_time ASC
            LIMIT 10
        """, (BUSINESS_ID, today))
        upcoming_appointments = cursor.fetchall()

        cursor.execute("""
            SELECT
                a.appointment_id,
                a.appointment_date,
                a.start_time,
                c.full_name AS client_name,
                s.name AS service_name,
                aps.status_name AS status_name
            FROM appointments_v2 a
            LEFT JOIN clients c ON c.client_id = a.client_id
            LEFT JOIN services s ON s.service_id = a.service_id
            LEFT JOIN appointment_status aps ON aps.id = a.status_id
            WHERE a.business_id = ?
            ORDER BY a.created_at DESC
            LIMIT 10
        """, (BUSINESS_ID,))
        recent_appointments = cursor.fetchall()

        return templates.TemplateResponse(
            request=request,
            name="dashboard.html",
            context={
                "appointments": appointments,
                "upcoming_appointments": upcoming_appointments,
                "recent_appointments": recent_appointments,
                "clients": clients,
                "staff": staff,
                "services": services,
                "reminders": [],
                "total": total_appointments,
                "revenue": round(float(revenue), 2),
                "vip": 0,
                "today_appointments": today_appointments,
                "pending_count": pending_count,
                "confirmed_count": confirmed_count,
                "completed_count": completed_count,
                "total_clients": total_clients,
                "returning_percentage": returning_percentage,
                "top_service": top_service,
                "today": today,
            },
        )
    finally:
        # Shared application connection: do not close it here.
        pass


# ==========================================================
# ANALYTICS PAGE
# ==========================================================

@router.get("/analytics")
async def analytics_page(request: Request):
    redirect = require_login(request)
    if redirect:
        return redirect

    return templates.TemplateResponse(
        request=request,
        name="analytics.html",
        context={"today": date.today().isoformat()},
    )


# ==========================================================
# ANALYTICS DATA API
# ==========================================================

@router.get("/api/analytics")
async def analytics_data(request: Request):
    redirect = require_login(request)
    if redirect:
        return redirect

    conn = get_connection()
    try:
        cursor = conn.cursor()
        price_sql = _service_price_sql(conn)
        today = date.today().isoformat()

        cursor.execute(f"""
            SELECT COALESCE(SUM({price_sql}), 0)
            FROM appointments_v2 a
            LEFT JOIN services s ON s.service_id = a.service_id
            WHERE a.business_id = ? AND a.status_id = 5
        """, (BUSINESS_ID,))
        revenue = float(cursor.fetchone()[0] or 0)

        cursor.execute("""
            SELECT COUNT(*) FROM clients
            WHERE business_id = ? AND active = 1
        """, (BUSINESS_ID,))
        clients = cursor.fetchone()[0] or 0

        cursor.execute("""
            SELECT COUNT(*) FROM appointments_v2
            WHERE business_id = ?
        """, (BUSINESS_ID,))
        appointments = cursor.fetchone()[0] or 0

        cursor.execute("""
            SELECT COUNT(*) FROM appointments_v2
            WHERE business_id = ? AND appointment_date = ?
        """, (BUSINESS_ID, today))
        today_count = cursor.fetchone()[0] or 0

        status_counts = {}
        for status_id, key in [(1, "pending"), (2, "confirmed"), (5, "completed"), (4, "cancelled")]:
            cursor.execute("""
                SELECT COUNT(*) FROM appointments_v2
                WHERE business_id = ? AND status_id = ?
            """, (BUSINESS_ID, status_id))
            status_counts[key] = cursor.fetchone()[0] or 0

        cursor.execute("""
            SELECT COUNT(*) FROM (
                SELECT client_id FROM appointments_v2
                WHERE business_id = ?
                GROUP BY client_id HAVING COUNT(*) > 1
            )
        """, (BUSINESS_ID,))
        returning_clients = cursor.fetchone()[0] or 0
        returning_pct = round((returning_clients / clients) * 100, 1) if clients else 0

        cursor.execute("""
            SELECT COALESCE(s.name, 'Unknown'), COUNT(*)
            FROM appointments_v2 a
            LEFT JOIN services s ON s.service_id = a.service_id
            WHERE a.business_id = ?
            GROUP BY a.service_id
            ORDER BY COUNT(*) DESC
            LIMIT 1
        """, (BUSINESS_ID,))
        top = cursor.fetchone()
        top_service = top[0] if top else "None"
        top_service_count = top[1] if top else 0

        total = appointments
        cancelled = status_counts["cancelled"]
        completed = status_counts["completed"]
        cancellation_rate = round((cancelled / total) * 100, 1) if total else 0
        completion_rate = round((completed / total) * 100, 1) if total else 0
        avg_booking = round(revenue / completed, 2) if completed else 0

        risk = 0
        if cancellation_rate >= 30: risk += 2
        elif cancellation_rate >= 15: risk += 1
        if total and completion_rate < 50: risk += 1
        if clients and returning_pct < 20: risk += 1

        health = "Excellent" if risk == 0 else "Good" if risk == 1 else "Needs Attention" if risk == 2 else "At Risk"

        cursor.execute("""
            SELECT COALESCE(s.name, 'Unknown'), COUNT(*)
            FROM appointments_v2 a
            LEFT JOIN services s ON s.service_id = a.service_id
            WHERE a.business_id = ?
            GROUP BY a.service_id ORDER BY COUNT(*) DESC
        """, (BUSINESS_ID,))
        service_breakdown = [{"service": r[0], "appointments": r[1]} for r in cursor.fetchall()]

        cursor.execute("""
            SELECT appointment_date, COUNT(*)
            FROM appointments_v2
            WHERE business_id = ?
            GROUP BY appointment_date
            ORDER BY appointment_date DESC LIMIT 7
        """, (BUSINESS_ID,))
        daily = list(reversed(cursor.fetchall()))

        return {
            "revenue": round(revenue, 2),
            "clients": clients,
            "appointments": appointments,
            "today": today_count,
            "pending": status_counts["pending"],
            "confirmed": status_counts["confirmed"],
            "completed": completed,
            "cancelled": cancelled,
            "returning": returning_pct,
            "returning_clients": returning_clients,
            "top": top_service,
            "top_service_count": top_service_count,
            "average_booking": avg_booking,
            "cancellation_rate": cancellation_rate,
            "completion_rate": completion_rate,
            "risk": risk,
            "business_health": health,
            "service_breakdown": service_breakdown,
            "daily_appointments": {
                "labels": [r[0] for r in daily],
                "values": [r[1] for r in daily],
            },
        }
    finally:
        pass


# ==========================================================
# REVENUE CHART
# ==========================================================

@router.get("/chart/revenue")
async def revenue_chart(request: Request):
    redirect = require_login(request)
    if redirect:
        return redirect

    conn = get_connection()
    try:
        cursor = conn.cursor()
        price_sql = _service_price_sql(conn)

        cursor.execute(f"""
            SELECT
                a.appointment_date AS day,
                COALESCE(SUM({price_sql}), 0) AS revenue
            FROM appointments_v2 a
            LEFT JOIN services s ON s.service_id = a.service_id
            WHERE a.business_id = ? AND a.status_id = 5
            GROUP BY a.appointment_date
            ORDER BY a.appointment_date DESC
            LIMIT 7
        """, (BUSINESS_ID,))

        rows = cursor.fetchall()
        rows = list(reversed(rows))

        return {
            "labels": [row[0] for row in rows],
            "values": [round(float(row[1] or 0), 2) for row in rows],
            "data": rows,
        }
    finally:
        # Shared application connection: do not close it here.
        pass


# ==========================================================
# SERVICE CHART
# ==========================================================

@router.get("/chart/services")
async def services_chart(request: Request):
    redirect = require_login(request)
    if redirect:
        return redirect

    conn = get_connection()
    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                COALESCE(s.name, 'Unknown') AS service,
                COUNT(*) AS total
            FROM appointments_v2 a
            LEFT JOIN services s ON s.service_id = a.service_id
            WHERE a.business_id = ?
            GROUP BY a.service_id
            ORDER BY total DESC
        """, (BUSINESS_ID,))

        rows = cursor.fetchall()

        return {
            "labels": [row[0] for row in rows],
            "values": [row[1] for row in rows],
            "data": rows,
        }
    finally:
        # Shared application connection: do not close it here.
        pass
