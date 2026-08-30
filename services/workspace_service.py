from database.workspace_repository import WorkspaceRepository


class WorkspaceService:

    def __init__(self):

        self.repository = WorkspaceRepository()

    def get_workspaces(self, user_id):

        return self.repository.get_workspaces(user_id)