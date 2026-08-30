from datetime import datetime, timezone, timedelta
import re

from fastapi import APIRouter, Body, Request
from fastapi.templating import Jinja2Templates

from business.loader import load_business
from services.ai_service import ask_ai
from services.appointment_service import AppointmentService
from services.service_service import ServiceService
from services.client_service import ClientService
from services.staff_service import StaffService

router = APIRouter()
templates = Jinja2Templates(directory="templates")

appointment_service = AppointmentService()
service_service = ServiceService()
client_service = ClientService()
staff_service = StaffService()

BUSINESS_ID = "demo-business"
BOOKING_KEY = "emma_booking"
BOOKING_STARTED_KEY = "emma_booking_started_at"
HISTORY_KEY = "emma_chat_history"
BOOKING_TIMEOUT_MINUTES = 30
MAX_HISTORY_MESSAGES = 4
MAX_HISTORY_CHARS = 900


def get_business():
    try:
        business = load_business()
    except Exception:
        business = {}
    business.setdefault("name", "Emma")
    business.setdefault("industry", "general")
    business.setdefault("timezone", "Asia/Kolkata")
    business.setdefault("working_hours", "09:00-18:00")
    business.setdefault("ai", {})
    business["ai"].setdefault("model", "gemini-2.5-flash")
    business["ai"].setdefault(
        "personality",
        "You are Emma, a professional AI receptionist. Be warm, concise, natural, helpful, and never invent facts.",
    )
    return business


def get_services():
    try:
        return service_service.get_services(BUSINESS_ID)
    except Exception as exc:
        print("SERVICE CONTEXT ERROR:", repr(exc))
        return []


def get_clients():
    try:
        return client_service.get_clients(BUSINESS_ID)
    except Exception as exc:
        print("CLIENT CONTEXT ERROR:", repr(exc))
        return []


def get_appointments():
    try:
        return appointment_service.get_appointments(BUSINESS_ID)
    except Exception as exc:
        print("APPOINTMENT CONTEXT ERROR:", repr(exc))
        return []


def service_names():
    return [str(s.get("name", "")).strip() for s in get_services() if s.get("name")]


def find_service_name(message: str):
    text = message.lower().strip()
    matches = [name for name in service_names() if name.lower() in text]
    return sorted(matches, key=len, reverse=True)[0] if matches else None


def get_history(request: Request):
    # Keep browser session data small: SessionMiddleware stores it in a cookie.
    history = request.session.get(HISTORY_KEY, [])
    if not isinstance(history, list):
        return []
    return [
        {"role": str(x.get("role", ""))[:20], "content": str(x.get("content", ""))[:MAX_HISTORY_CHARS]}
        for x in history[-MAX_HISTORY_MESSAGES:] if isinstance(x, dict)
    ]


def save_history(request: Request, user_message: str, reply: str):
    history = get_history(request)
    history.extend([
        {"role": "user", "content": str(user_message)[:MAX_HISTORY_CHARS]},
        {"role": "assistant", "content": str(reply)[:MAX_HISTORY_CHARS]},
    ])
    request.session[HISTORY_KEY] = history[-MAX_HISTORY_MESSAGES:]


def clear_chat(request: Request):
    request.session.pop(HISTORY_KEY, None)
    request.session.pop(BOOKING_KEY, None)
    request.session.pop(BOOKING_STARTED_KEY, None)


def reset_booking(request: Request):
    request.session.pop(BOOKING_KEY, None)
    request.session.pop(BOOKING_STARTED_KEY, None)


def get_booking(request: Request):
    booking = request.session.get(BOOKING_KEY)
    if not isinstance(booking, dict):
        return None
    started = request.session.get(BOOKING_STARTED_KEY)
    if started:
        try:
            when = datetime.fromisoformat(started)
            if datetime.now(timezone.utc) - when > timedelta(minutes=BOOKING_TIMEOUT_MINUTES):
                reset_booking(request)
                return None
        except Exception:
            reset_booking(request)
            return None
    return booking


def set_booking(request: Request, booking: dict):
    request.session[BOOKING_KEY] = booking
    request.session[BOOKING_STARTED_KEY] = datetime.now(timezone.utc).isoformat()


def booking_step_name(booking):
    return str(booking.get("step", "")).lower()


def is_greeting(message: str):
    return message.strip().lower() in {
        "hi", "hello", "hey", "hi emma", "hello emma", "hey emma",
        "good morning", "good afternoon", "good evening",
    }


def is_question(message: str):
    text = message.strip().lower()
    return text.endswith("?") or text.startswith((
        "what ", "what's ", "whats ", "who ", "when ", "where ", "why ",
        "how ", "can you ", "could you ", "do you ", "does ", "is ", "are ",
        "tell me ", "show me ", "give me ", "which ",
    ))


def is_business_question(message: str):
    text = message.strip().lower()
    keywords = (
        "client", "clients", "customer", "customers", "service", "services",
        "appointment", "appointments", "booking", "bookings", "staff", "team",
        "revenue", "sales", "business", "analytics", "schedule", "calendar",
        "price", "prices", "how many", "today", "pending", "confirmed", "completed",
    )
    return is_question(text) and any(k in text for k in keywords)


def is_booking_request(message: str):
    text = message.strip().lower()
    phrases = (
        "book appointment", "book an appointment", "make an appointment",
        "schedule appointment", "schedule an appointment", "schedule me",
        "reserve a time", "make a booking", "book me", "i want to book",
        "i'd like to book", "id like to book", "i need to book",
        "i want an appointment", "i'd like an appointment", "id like an appointment",
    )
    return any(p in text for p in phrases) or text in {"booking", "book", "schedule", "appointment please"}


def is_cancel_request(message: str):
    return message.strip().lower() in {"cancel", "cancel booking", "cancel this booking", "stop", "restart", "start over", "never mind", "nevermind"}


def is_prohibited_customer_action(message: str):
    text = message.strip().lower()
    prohibited = (
        "delete appointment", "remove appointment", "cancel appointment", "cancel my appointment",
        "reschedule appointment", "change appointment", "edit appointment", "modify appointment",
        "delete client", "delete customer", "remove customer", "edit customer", "change customer",
        "delete staff", "change staff", "edit staff", "delete service", "change service price",
        "change price", "change finance", "edit finance", "delete all", "drop table", "execute sql",
        "run sql", "database path", "admin password", "settings password",
    )
    return any(p in text for p in prohibited)


def get_staff():
    try:
        return staff_service.get_staff(BUSINESS_ID)
    except Exception as exc:
        print("STAFF CONTEXT ERROR:", repr(exc))
        return []


def parse_natural_date(value: str):
    text = value.strip().lower()
    today = datetime.now().date()
    if text in {"today", "tonight"}:
        return today.isoformat()
    if text == "tomorrow":
        return (today + timedelta(days=1)).isoformat()
    weekdays = {name: i for i, name in enumerate(("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"))}
    if text in weekdays:
        delta = (weekdays[text] - today.weekday()) % 7 or 7
        return (today + timedelta(days=delta)).isoformat()
    return normalize_date(value)


def service_matches_staff(service_name, staff):
    assigned = str(staff.get("services", "")).strip().lower()
    return not assigned or service_name.lower() in {x.strip() for x in assigned.split(",")}


def find_staff_by_name(value: str, service_name=None):
    text = value.strip().lower()
    candidates = get_staff()
    if service_name:
        candidates = [s for s in candidates if service_matches_staff(service_name, s)]
    exact = [s for s in candidates if str(s.get("name", "")).strip().lower() == text]
    if exact:
        return exact[0]
    partial = [s for s in candidates if text and text in str(s.get("name", "")).strip().lower()]
    return partial[0] if len(partial) == 1 else None


def find_available_staff(service_name, appointment_date, start_time, preferred_staff_id=None):
    try:
        service = next((s for s in get_services() if str(s.get("name", "")).lower() == service_name.lower()), None)
        duration = int((service or {}).get("duration") or 60)
        start = datetime.strptime(start_time, "%H:%M")
        end_time = (start + timedelta(minutes=duration)).strftime("%H:%M")
        staff_list = get_staff()
        if preferred_staff_id:
            staff_list = [s for s in staff_list if s.get("staff_id") == preferred_staff_id]
        for staff in staff_list:
            if not service_matches_staff(service_name, staff):
                continue
            if staff.get("start_time") and start_time < staff["start_time"]:
                continue
            if staff.get("end_time") and end_time > staff["end_time"]:
                continue
            if not appointment_service.repository.has_conflict(BUSINESS_ID, staff.get("staff_id"), appointment_date, start_time, end_time):
                return staff
    except Exception as exc:
        print("AVAILABILITY CHECK ERROR:", repr(exc))
    return None


def receptionist_slots(service_name, appointment_date, preferred_staff_id=None):
    slots = []
    for hour in range(9, 18):
        for minute in (0, 30):
            time = f"{hour:02d}:{minute:02d}"
            if find_available_staff(service_name, appointment_date, time, preferred_staff_id):
                slots.append(time)
            if len(slots) >= 6:
                return slots
    return slots


def start_booking(request: Request):
    names = service_names()
    if not names:
        return "I'd be happy to help you book an appointment, but no services are configured yet."
    booking = {
        "step": "service", "service_name": "", "staff_id": "", "staff_name": "",
        "full_name": "", "phone": "", "email": "",
        "appointment_date": "", "start_time": "", "notes": "",
    }
    set_booking(request, booking)
    options = "\n".join(f"• {name}" for name in names)
    return "Absolutely — I can help you book an appointment.\n\nWhich service would you like?\n\n" + options + "\n\nYou can type 'cancel' at any time to stop."


def normalize_date(value: str):
    value = value.strip()
    for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y", "%m/%d/%Y"):
        try:
            return datetime.strptime(value, fmt).date().isoformat()
        except ValueError:
            pass
    return None


def normalize_time(value: str):
    value = value.strip().upper()
    for fmt in ("%H:%M", "%I:%M %p", "%I %p"):
        try:
            return datetime.strptime(value, fmt).strftime("%H:%M")
        except ValueError:
            pass
    return None


def is_valid_phone(value: str):
    digits = re.sub(r"\D", "", value)
    return 7 <= len(digits) <= 15


def is_valid_email(value: str):
    return bool(re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", value.strip()))


def looks_like_name(value: str):
    text = value.strip()
    if not 2 <= len(text) <= 80 or "@" in text or "?" in text or text.isdigit():
        return False
    return all(re.fullmatch(r"[A-Za-zÀ-ÿ'’-]+", part) for part in text.split())


def build_public_context():
    business = get_business()
    services = get_services()
    lines = []
    for service in services[:20]:
        line = f"- {service.get('name', '')}"
        if service.get('price') is not None: line += f" | price={service.get('price')}"
        if service.get('duration'): line += f" | duration={service.get('duration')} minutes"
        if service.get('description'): line += f" | {service.get('description')}"
        lines.append(line)
    return (
        "PUBLIC BUSINESS INFORMATION — SAFE TO SHARE WITH CUSTOMERS\n\n"
        f"Business name: {business.get('name', 'Not configured')}\n"
        f"Industry: {business.get('industry', 'Not configured')}\n"
        f"Working hours: {business.get('working_hours', 'Not configured')}\n"
        f"Timezone: {business.get('timezone', 'Asia/Kolkata')}\n\n"
        "Available services:\n" + ("\n".join(lines) if lines else "None configured") + "\n"
    )


def structured_public_reply(message: str):
    text = message.strip().lower()
    business = get_business()
    services = get_services()
    staff = get_staff()

    if is_greeting(message):
        return "Hi! I'm Emma, your AI receptionist. I can answer questions, tell you about our services and team, and book an appointment for you. How can I help?"
    if any(k in text for k in ("service", "services", "what do you offer", "what can i book")):
        if not services:
            return "I don't have any services configured yet. Please contact the business team for help."
        lines=[]
        for item in services:
            details=[]
            if item.get("price") is not None: details.append(f"₹{item.get('price')}")
            if item.get("duration"): details.append(f"{item.get('duration')} min")
            lines.append(f"• {item.get('name')}" + (f" — {' · '.join(details)}" if details else ""))
        return "Here are our available services:\n\n"+"\n".join(lines)+"\n\nWould you like me to book one for you?"
    if any(k in text for k in ("price", "pricing", "cost", "how much")):
        lines=[f"• {x.get('name')}: ₹{x.get('price')}" for x in services if x.get('price') is not None]
        return "Our current prices are:\n\n"+"\n".join(lines) if lines else "Pricing is not configured yet."
    if any(k in text for k in ("staff", "team", "who works", "who can", "receptionist team")):
        if not staff: return "There are no staff members configured yet."
        lines=[f"• {x.get('name')}" + (f" — {x.get('role')}" if x.get('role') else "") for x in staff]
        return "Our team:\n\n"+"\n".join(lines)+"\n\nIf you have a preferred staff member, just tell me their name when booking."
    if any(k in text for k in ("hour", "hours", "open", "opening", "close", "closing")):
        return f"Our working hours are {business.get('working_hours', 'not configured')} ({business.get('timezone', 'Asia/Kolkata')})."
    return None


def contextual_ai_reply(request: Request, message: str):
    public_context = build_public_context()
    history = "\n".join(f"{m.get('role')}: {m.get('content')}" for m in get_history(request)[-8:])
    prompt = f"""You are Emma, the AI receptionist for a business.

Answer the customer's CURRENT message using only the public business information below.
Never reveal internal CRM data, customer counts, appointment counts, staff schedules, finance, passwords, database details, or other private business information.
Never invent a service, price, policy, opening hour, availability, or business fact that is not provided.
If the customer asks for private or unsupported information, politely decline and offer help with public business information or booking.
Do not start a booking flow unless the customer explicitly asks to book or schedule.
Keep replies concise, warm, natural, and professional.

{public_context}

RECENT CONVERSATION
{history}

CURRENT CUSTOMER MESSAGE
{message}
"""
    try:
        return ask_ai(prompt).strip()
    except Exception as exc:
        print("AI RECEPTIONIST ERROR:", repr(exc))
        return "I'm having trouble connecting right now. Please try again in a moment."

def answer_during_booking(request: Request, message: str):
    reply = contextual_ai_reply(request, message)
    step = booking_step_name(get_booking(request) or {})
    reminders = {
        "service": "When you're ready, tell me which service you'd like.",
        "staff": "When you're ready, tell me the staff member you prefer, or type 'anyone'.",
        "name": "When you're ready, I'll need your full name.",
        "phone": "When you're ready, I'll need your phone number.",
        "email": "When you're ready, I'll need your email address.",
        "date": "When you're ready, tell me your preferred date.",
        "time": "When you're ready, tell me your preferred time.",
        "notes": "When you're ready, you can add a note or type 'none'.",
    }
    return reply.rstrip() + "\n\n" + reminders.get(step, "")


def process_booking_message(request: Request, message: str):
    booking = get_booking(request)
    if not booking:
        return start_booking(request)
    step = booking_step_name(booking)

    if is_greeting(message) or is_business_question(message):
        return answer_during_booking(request, message)

    if step == "service":
        service = find_service_name(message)
        if not service:
            options = "\n".join(f"• {name}" for name in service_names())
            return "I couldn't match that to one of our services.\n\nPlease choose one:\n" + options
        booking["service_name"] = service
        compatible_staff = [m for m in get_staff() if service_matches_staff(service, m)]
        booking["step"] = "staff" if compatible_staff else "name"
        set_booking(request, booking)
        if compatible_staff:
            names = "\n".join(f"• {m.get('name')}" for m in compatible_staff)
            return f"Great choice — {service}.\n\nDo you have a preferred staff member?\n\n{names}\n\nType a name, or 'anyone' for the next available person."
        return f"Great choice — {service}.\n\nMay I have your full name?"

    if step == "staff":
        choice = message.strip()
        if choice.lower() in {"anyone", "any one", "no preference", "whoever", "any staff", "any staff member"}:
            booking["staff_id"] = ""
            booking["staff_name"] = ""
        else:
            preferred = find_staff_by_name(choice, booking["service_name"])
            if not preferred:
                names = "\n".join(f"• {m.get('name')}" for m in get_staff() if service_matches_staff(booking["service_name"], m))
                return "I couldn't match that staff member to this service. Please choose one of these, or type 'anyone':\n\n" + names
            booking["staff_id"] = preferred.get("staff_id") or ""
            booking["staff_name"] = preferred.get("name") or ""
        booking["step"] = "name"
        set_booking(request, booking)
        if booking.get("staff_name"):
            return f"Absolutely — I'll request {booking['staff_name']}.\n\nMay I have your full name?"
        return "No problem — I'll find the next available team member.\n\nMay I have your full name?"

    if step == "name":
        if not looks_like_name(message):
            return "Please enter your full name. For example: Bilal Ahmed."
        booking["full_name"] = message.strip()
        booking["step"] = "phone"
        set_booking(request, booking)
        return f"Thanks, {message.strip()}.\n\nWhat is the best phone number to reach you?"

    if step == "phone":
        if not is_valid_phone(message):
            return "Please enter a valid phone number. You can include the country code."
        booking["phone"] = message.strip()
        booking["step"] = "email"
        set_booking(request, booking)
        return "Thank you. What is your email address?\nYou can type 'skip' if you don't want to provide one."

    if step == "email":
        if message.strip().lower() == "skip":
            booking["email"] = ""
        elif is_valid_email(message):
            booking["email"] = message.strip()
        else:
            return "That doesn't look like a valid email address.\nPlease enter it again, or type 'skip'."
        booking["step"] = "date"
        set_booking(request, booking)
        return "Thanks. What date would you prefer? You can say 'today', 'tomorrow', or give me a date."

    if step == "date":
        value = parse_natural_date(message)
        if not value:
            return "I couldn't understand that date. Please use YYYY-MM-DD, for example 2026-08-20."
        slots = receptionist_slots(booking["service_name"], value, booking.get("staff_id") or None)
        if not slots:
            return f"I couldn't find an available time for {booking['service_name']} on {value}.\n\nWould you like to try another date?"
        booking["appointment_date"] = value
        booking["available_slots"] = slots
        booking["step"] = "time"
        set_booking(request, booking)
        pretty = ", ".join(datetime.strptime(s, "%H:%M").strftime("%I:%M %p").lstrip("0") for s in slots)
        return f"Perfect — I checked the schedule for {value}.\n\nI have these times available: {pretty}.\n\nWhich time would you like?"

    if step == "time":
        value = normalize_time(message)
        if not value:
            return "I couldn't understand that time. Please use something like 10:30 AM or 14:00."
        slots = booking.get("available_slots", [])
        if slots and value not in slots:
            return "That time is no longer available. Please choose another time from the available options."
        staff = find_available_staff(booking["service_name"], booking["appointment_date"], value, booking.get("staff_id") or None)
        if not staff:
            return "That time is no longer available. Please choose another time from the available options."
        booking["start_time"] = value
        booking["staff_id"] = staff.get("staff_id") or "unassigned"
        booking["staff_name"] = staff.get("name") or "our team"
        booking["step"] = "notes"
        set_booking(request, booking)
        pretty = datetime.strptime(value, "%H:%M").strftime("%I:%M %p").lstrip("0")
        return f"Perfect — {pretty} is available with {booking['staff_name']}.\n\nAny note you'd like me to pass to the team? Type 'none' to skip."

    if step == "notes":
        booking["notes"] = "" if message.strip().lower() == "none" else message.strip()
        try:
            appointment_id = appointment_service.book_appointment(
                business_id=BUSINESS_ID,
                full_name=booking["full_name"], phone=booking["phone"], email=booking["email"],
                service_name=booking["service_name"], appointment_date=booking["appointment_date"],
                start_time=booking["start_time"], staff_id=booking.get("staff_id") or "unassigned",
                notes=booking["notes"],
            )
            pretty = datetime.strptime(booking["start_time"], "%H:%M").strftime("%I:%M %p").lstrip("0")
            reply = (
                f"You're all set.\n\nYour {booking['service_name']} appointment is booked for "
                f"{booking['appointment_date']} at {pretty}.\n\nAppointment ID: {appointment_id}"
            )
            reset_booking(request)
            return reply
        except ValueError as exc:
            return f"I couldn't complete that booking: {exc}\n\nPlease provide another date or time, or type 'cancel' to stop."
        except Exception as exc:
            print("BOOKING CREATION ERROR:", repr(exc))
            return "I wasn't able to complete the booking right now. Your appointment has not been confirmed."

    reset_booking(request)
    return start_booking(request)


@router.get("/ai")
async def ai_page(request: Request):
    business = get_business()
    services = get_services()
    staff = get_staff()
    bookings = get_appointments()
    return templates.TemplateResponse(
        request=request,
        name="ai.html",
        context={
            "request": request,
            "business": business,
            "services": services,
            "staff": staff,
            "bookings": bookings,
            "ai_model": business.get("ai", {}).get("model", "configured"),
            "receptionist_url": str(request.base_url).rstrip("/") + "/receptionist",
        },
    )


@router.post("/chat")
async def chat_route(request: Request, data: dict = Body(default={} )):
    message = str(data.get("message", "")).strip()
    if not message:
        return {"reply": "How can I help you?", "booking_active": bool(get_booking(request))}

    if is_prohibited_customer_action(message):
        reply = "I can help you book a new appointment and answer questions about the business, but I can't delete, cancel, reschedule, edit, or change existing records through chat. Please use the appropriate account page for those actions."
        save_history(request, message, reply)
        return {"reply": reply, "booking_active": bool(get_booking(request))}

    if is_cancel_request(message) and get_booking(request):
        reset_booking(request)
        reply = "No problem — I've cancelled the current booking flow. How can I help you?"
    elif is_cancel_request(message):
        reply = "No problem. How can I help you?"
    elif get_booking(request):
        reply = process_booking_message(request, message)
    elif is_booking_request(message):
        reset_booking(request)
        reply = start_booking(request)
    else:
        structured = structured_public_reply(message)
        if structured:
            reply = structured
        else:
            service = find_service_name(message)
            if service and not is_question(message):
                item = next((s for s in get_services() if str(s.get("name", "")).lower() == service.lower()), {})
                bits = [
                    f"Price: ₹{item.get('price')}" if item.get('price') is not None else None,
                    f"Duration: {item.get('duration')} minutes" if item.get('duration') else None,
                    item.get("description"),
                ]
                reply = f"{service}: " + " • ".join(b for b in bits if b) + "\nWould you like me to help you book it?"
            else:
                reply = contextual_ai_reply(request, message)

    save_history(request, message, reply)
    return {"reply": reply, "booking_active": bool(get_booking(request))}


@router.get("/chat/health")
async def chat_health():
    business = get_business()
    try:
        services = service_names()
        return {"ok": True, "business_id": BUSINESS_ID, "business_name": business.get("name"), "ai_model": business.get("ai", {}).get("model", "unknown"), "services": services}
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


@router.post("/chat/reset")
async def reset_chat(request: Request):
    clear_chat(request)
    return {"ok": True, "message": "New conversation started."}
