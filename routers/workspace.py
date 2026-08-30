from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates

from services.workspace_service import WorkspaceService

router = APIRouter()

templates = Jinja2Templates(directory="templates")

workspace_service = WorkspaceService()


@router.get("/workspace")
async def workspace(request: Request):

    user_id = "demo-user"

    workspaces = workspace_service.get_workspaces(
        user_id
    )

    return templates.TemplateResponse(
        request=request,
        name="pages/workspace.html",
        context={
            "workspaces": workspaces
        }
    )