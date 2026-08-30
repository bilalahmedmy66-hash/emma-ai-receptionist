# Emma V2 — Final Runbook

## Start

```powershell
cd C:\Users\bilal\OneDrive\Desktop\emma-v2
uvicorn main:app --reload
```

Open `http://127.0.0.1:8000/`.

## Admin

Use the credentials configured in the application's auth flow. Do not commit `.env` or production secrets to a public repository.

## Final QA

- Login / logout
- Dashboard
- Clients
- Services
- Staff
- Appointments
- Finance
- Analytics
- Emma AI
- AI → CRM actions
- AI business intelligence
- Smart scheduling
- Mobile at 400px and desktop at 1280px+
- Repeated navigation between Finance, Appointments, and AI

## Important

The working UI and Finance mobile layout are frozen. Make targeted changes only if a QA test demonstrates a real defect.
