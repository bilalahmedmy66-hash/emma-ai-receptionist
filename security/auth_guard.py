from fastapi import Request
from fastapi.responses import RedirectResponse


def require_login(request: Request):

    if not request.session.get("logged_in"):
        return RedirectResponse(
            url="/login",
            status_code=303
        )

    return None