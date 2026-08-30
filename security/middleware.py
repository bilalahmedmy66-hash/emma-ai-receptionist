import time
from collections import defaultdict, deque
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse, RedirectResponse

PUBLIC_EXACT = {
    "/login", "/logout", "/", "/landing", "/pricing", "/features", "/demo",
    "/receptionist", "/chat", "/chat/reset", "/chat/health",
}
PUBLIC_PREFIXES = ("/static/",)
PROTECTED_PREFIXES = (
    "/dashboard", "/analytics", "/chart/", "/clients", "/appointments",
    "/services", "/staff", "/finance", "/ai", "/chat", "/settings",
    "/workspace", "/overview", "/status/", "/delete/", "/search_client/",
)

# Lightweight in-process throttling. It protects the dev/local server without
# adding another dependency. A production deployment should use a shared limiter.
_BUCKETS = defaultdict(deque)
WINDOW = 60
LOGIN_LIMIT = 10
CHAT_LIMIT = 30


def _allowed_public(path: str) -> bool:
    return path in PUBLIC_EXACT or any(path.startswith(p) for p in PUBLIC_PREFIXES)


def _protected(path: str) -> bool:
    return any(path == p.rstrip("/") or path.startswith(p) for p in PROTECTED_PREFIXES)


def _rate_ok(key: str, limit: int) -> bool:
    now = time.monotonic()
    q = _BUCKETS[key]
    while q and now - q[0] > WINDOW:
        q.popleft()
    if len(q) >= limit:
        return False
    q.append(now)
    return True


class SecurityMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        path = request.url.path
        method = request.method.upper()

        # Authentication boundary: public marketing/login routes remain public;
        # CRM and AI routes require an authenticated session.
        if _protected(path) and not _allowed_public(path):
            if not request.session.get("logged_in"):
                if path.startswith("/chat") and method in {"POST", "PUT", "PATCH", "DELETE"}:
                    return JSONResponse({"detail": "Authentication required."}, status_code=401)
                return RedirectResponse("/login", status_code=303)

        # Rate-limit expensive/state-changing endpoints.
        client = request.client.host if request.client else "unknown"
        if path == "/login" and method == "POST":
            if not _rate_ok(f"login:{client}", LOGIN_LIMIT):
                return JSONResponse({"detail": "Too many login attempts. Please wait a minute."}, status_code=429)
        if path == "/chat" and method == "POST":
            if not _rate_ok(f"chat:{client}", CHAT_LIMIT):
                return JSONResponse({"detail": "Too many requests. Please wait a minute."}, status_code=429)

        try:
            response = await call_next(request)
        except Exception:
            # Never expose internal stack traces or database details to clients.
            if path.startswith("/chat"):
                return JSONResponse({"detail": "Emma could not complete that request right now."}, status_code=500)
            return JSONResponse({"detail": "Emma encountered an internal error. Please try again."}, status_code=500)

        # Baseline browser hardening. CSP is intentionally not forced here because
        # the existing UI uses inline scripts/styles and third-party chart assets.
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.headers.setdefault("Permissions-Policy", "camera=(), microphone=(self), geolocation=()")
        response.headers.setdefault("Cache-Control", "no-store") if path.startswith(("/chat", "/ai", "/clients", "/appointments", "/finance", "/settings")) else None
        return response
