from database.staff_repository import StaffRepository


class StaffService:

    def __init__(self):

        self.repository = StaffRepository()

    # ==========================================================
    # CREATE STAFF
    # ==========================================================

    def create_staff(
        self,
        business_id,
        name,
        role,
        services,
        start_time,
        end_time
    ):

        name = name.strip()
        role = role.strip()
        services = services.strip()

        # ------------------------------------------------------
        # Validation
        # ------------------------------------------------------

        if not name:
            raise ValueError(
                "Staff name is required."
            )

        if not role:
            raise ValueError(
                "Role is required."
            )

        if not start_time:
            raise ValueError(
                "Start time is required."
            )

        if not end_time:
            raise ValueError(
                "End time is required."
            )

        # ------------------------------------------------------
        # Check duplicate staff
        # ------------------------------------------------------

        staff = self.repository.get_by_business(
            business_id
        )

        for member in staff:

            if member["name"].lower() == name.lower():

                raise ValueError(
                    "Staff member already exists."
                )

        # ------------------------------------------------------
        # Create staff + assign services
        # ------------------------------------------------------

        return self.repository.create(
            business_id,
            name,
            role,
            services,
            start_time,
            end_time
        )

    # ==========================================================
    # GET STAFF
    # ==========================================================

    def get_staff(
        self,
        business_id
    ):

        return self.repository.get_by_business(
            business_id
        )

    # ==========================================================
    # GET STAFF BY ID
    # ==========================================================

    def get_staff_by_id(
        self,
        staff_id,
        business_id
    ):

        return self.repository.get_by_id(
            staff_id,
            business_id
        )

    # ==========================================================
    # UPDATE STAFF
    # ==========================================================

    def update_staff(
        self,
        staff_id,
        business_id,
        name,
        role,
        services,
        start_time,
        end_time
    ):

        name = name.strip()
        role = role.strip()
        services = services.strip()

        if not name:
            raise ValueError(
                "Staff name is required."
            )

        if not role:
            raise ValueError(
                "Role is required."
            )

        if not start_time:
            raise ValueError(
                "Start time is required."
            )

        if not end_time:
            raise ValueError(
                "End time is required."
            )

        self.repository.update(
            staff_id,
            business_id,
            name,
            role,
            services,
            start_time,
            end_time
        )

    # ==========================================================
    # DELETE STAFF
    # ==========================================================

    def delete_staff(
        self,
        staff_id,
        business_id
    ):

        self.repository.delete(
            staff_id,
            business_id
        )