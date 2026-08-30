class WorkspaceRepository:

    def get_workspaces(self, user_id):

        return [

            {
                "id": "1",
                "name": "Bella Med Spa",
                "industry": "Medical Spa",
                "employees": 18,
                "customers": 1243,
                "status": "Active"
            },

            {
                "id": "2",
                "name": "Royal Dental",
                "industry": "Dental Clinic",
                "employees": 9,
                "customers": 842,
                "status": "Active"
            },

            {
                "id": "3",
                "name": "Prime Realty",
                "industry": "Real Estate",
                "employees": 31,
                "customers": 267,
                "status": "Active"
            }

        ]