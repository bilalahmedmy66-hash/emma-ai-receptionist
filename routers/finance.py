from fastapi import APIRouter, Request, Form
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from database.db import get_connection
from datetime import date
import uuid

router = APIRouter()
templates = Jinja2Templates(directory="templates")

BUSINESS_ID = "demo-business"


def _ensure_finance_tables():
    """Keep Finance usable on existing Emma databases."""
    conn = get_connection()
    try:
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS payments(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                business_id TEXT NOT NULL,
                payment_id TEXT UNIQUE NOT NULL,
                appointment_id TEXT,
                client_id TEXT,
                amount REAL NOT NULL,
                payment_method TEXT,
                payment_status TEXT DEFAULT 'Pending',
                transaction_reference TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS invoices(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                business_id TEXT NOT NULL,
                invoice_id TEXT UNIQUE NOT NULL,
                appointment_id TEXT,
                client_id TEXT,
                total REAL,
                tax REAL DEFAULT 0,
                discount REAL DEFAULT 0,
                final_amount REAL,
                invoice_status TEXT DEFAULT 'Pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS revenue(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                business_id TEXT NOT NULL,
                appointment_id TEXT,
                amount REAL,
                revenue_date TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.commit()
    finally:
        conn.close()


@router.get("/finance")
async def finance_page(request: Request):
    _ensure_finance_tables()

    conn = get_connection()
    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT COALESCE(SUM(amount), 0)
            FROM revenue
            WHERE business_id = ?
        """, (BUSINESS_ID,))
        total_revenue = float(cursor.fetchone()[0] or 0)

        cursor.execute("""
            SELECT COALESCE(SUM(amount), 0)
            FROM revenue
            WHERE business_id = ?
              AND revenue_date = ?
        """, (BUSINESS_ID, date.today().isoformat()))
        today_revenue = float(cursor.fetchone()[0] or 0)

        cursor.execute("""
            SELECT COALESCE(SUM(amount), 0)
            FROM payments
            WHERE business_id = ?
              AND payment_status = 'Pending'
        """, (BUSINESS_ID,))
        pending_payments = float(cursor.fetchone()[0] or 0)

        cursor.execute("""
            SELECT COALESCE(SUM(final_amount), 0)
            FROM invoices
            WHERE business_id = ?
              AND invoice_status = 'Pending'
        """, (BUSINESS_ID,))
        pending_invoices = float(cursor.fetchone()[0] or 0)

        cursor.execute("""
            SELECT
                r.id,
                r.amount,
                r.revenue_date,
                r.appointment_id,
                r.created_at
            FROM revenue r
            WHERE r.business_id = ?
            ORDER BY r.id DESC
            LIMIT 50
        """, (BUSINESS_ID,))
        revenue_rows = [dict(row) for row in cursor.fetchall()]

        cursor.execute("""
            SELECT
                p.id,
                p.payment_id,
                p.client_id,
                p.amount,
                p.payment_method,
                p.payment_status,
                p.transaction_reference,
                p.created_at
            FROM payments p
            WHERE p.business_id = ?
            ORDER BY p.id DESC
            LIMIT 50
        """, (BUSINESS_ID,))
        payment_rows = [dict(row) for row in cursor.fetchall()]

        cursor.execute("""
            SELECT
                i.id,
                i.invoice_id,
                i.client_id,
                i.total,
                i.tax,
                i.discount,
                i.final_amount,
                i.invoice_status,
                i.created_at
            FROM invoices i
            WHERE i.business_id = ?
            ORDER BY i.id DESC
            LIMIT 50
        """, (BUSINESS_ID,))
        invoice_rows = [dict(row) for row in cursor.fetchall()]

        return templates.TemplateResponse(
            request=request,
            name="pages/finance.html",
            context={
                "request": request,
                "total_revenue": total_revenue,
                "today_revenue": today_revenue,
                "pending_payments": pending_payments,
                "pending_invoices": pending_invoices,
                "revenue_rows": revenue_rows,
                "payment_rows": payment_rows,
                "invoice_rows": invoice_rows,
                "today": date.today().isoformat(),
            }
        )
    finally:
        conn.close()


@router.post("/finance/revenue/add")
async def add_revenue(
    amount: float = Form(...),
    revenue_date: str = Form(...),
    appointment_id: str = Form("")
):
    _ensure_finance_tables()

    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO revenue(
                business_id,
                appointment_id,
                amount,
                revenue_date
            )
            VALUES (?, ?, ?, ?)
        """, (
            BUSINESS_ID,
            appointment_id or None,
            amount,
            revenue_date
        ))
        conn.commit()
    finally:
        conn.close()

    return RedirectResponse("/finance", status_code=303)


@router.post("/finance/payment/add")
async def add_payment(
    amount: float = Form(...),
    client_id: str = Form(""),
    appointment_id: str = Form(""),
    payment_method: str = Form("Cash"),
    payment_status: str = Form("Paid"),
    transaction_reference: str = Form("")
):
    _ensure_finance_tables()

    conn = get_connection()
    try:
        cursor = conn.cursor()

        payment_id = str(uuid.uuid4())

        cursor.execute("""
            INSERT INTO payments(
                business_id,
                payment_id,
                appointment_id,
                client_id,
                amount,
                payment_method,
                payment_status,
                transaction_reference
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            BUSINESS_ID,
            payment_id,
            appointment_id or None,
            client_id or None,
            amount,
            payment_method,
            payment_status,
            transaction_reference or None
        ))

        # A Paid payment becomes revenue automatically.
        if payment_status.lower() == "paid":
            cursor.execute("""
                INSERT INTO revenue(
                    business_id,
                    appointment_id,
                    amount,
                    revenue_date
                )
                VALUES (?, ?, ?, ?)
            """, (
                BUSINESS_ID,
                appointment_id or None,
                amount,
                date.today().isoformat()
            ))

        conn.commit()
    finally:
        conn.close()

    return RedirectResponse("/finance", status_code=303)


@router.post("/finance/invoice/add")
async def add_invoice(
    client_id: str = Form(""),
    appointment_id: str = Form(""),
    total: float = Form(...),
    tax: float = Form(0),
    discount: float = Form(0),
    invoice_status: str = Form("Pending")
):
    _ensure_finance_tables()

    final_amount = total + tax - discount

    conn = get_connection()
    try:
        cursor = conn.cursor()

        invoice_id = str(uuid.uuid4())

        cursor.execute("""
            INSERT INTO invoices(
                business_id,
                invoice_id,
                appointment_id,
                client_id,
                total,
                tax,
                discount,
                final_amount,
                invoice_status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            BUSINESS_ID,
            invoice_id,
            appointment_id or None,
            client_id or None,
            total,
            tax,
            discount,
            final_amount,
            invoice_status
        ))

        conn.commit()
    finally:
        conn.close()

    return RedirectResponse("/finance", status_code=303)


@router.post("/finance/payment/status")
async def update_payment_status(
    payment_id: str = Form(...),
    status: str = Form(...)
):
    _ensure_finance_tables()

    conn = get_connection()
    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT amount, appointment_id, payment_status
            FROM payments
            WHERE payment_id = ?
              AND business_id = ?
        """, (payment_id, BUSINESS_ID))

        row = cursor.fetchone()

        if row:
            old_status = row["payment_status"]

            cursor.execute("""
                UPDATE payments
                SET payment_status = ?
                WHERE payment_id = ?
                  AND business_id = ?
            """, (status, payment_id, BUSINESS_ID))

            # Prevent duplicate revenue when changing a payment to Paid.
            if status.lower() == "paid" and old_status.lower() != "paid":
                cursor.execute("""
                    INSERT INTO revenue(
                        business_id,
                        appointment_id,
                        amount,
                        revenue_date
                    )
                    VALUES (?, ?, ?, ?)
                """, (
                    BUSINESS_ID,
                    row["appointment_id"],
                    row["amount"],
                    date.today().isoformat()
                ))

            conn.commit()
    finally:
        conn.close()

    return RedirectResponse("/finance", status_code=303)


@router.post("/finance/invoice/status")
async def update_invoice_status(
    invoice_id: str = Form(...),
    status: str = Form(...)
):
    _ensure_finance_tables()

    conn = get_connection()
    try:
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE invoices
            SET invoice_status = ?
            WHERE invoice_id = ?
              AND business_id = ?
        """, (status, invoice_id, BUSINESS_ID))

        conn.commit()
    finally:
        conn.close()

    return RedirectResponse("/finance", status_code=303)
