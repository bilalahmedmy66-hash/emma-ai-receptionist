from datetime import datetime, timedelta

from database.appointment_repository import AppointmentRepository
from database.service_repository import ServiceRepository
from database.staff_repository import StaffRepository
from services.client_service import ClientService


class AppointmentService:

    def __init__(self):

        self.repository = AppointmentRepository()

        self.service_repository = ServiceRepository()

        self.staff_repository = StaffRepository()

        self.client_service = ClientService()


    # ==================================================
    # STATUS MAP
    # ==================================================

    STATUS_MAP = {

        "Pending": 1,

        "Confirmed": 2,

        "Checked In": 3,

        "In Progress": 4,

        "Completed": 5,

        "Cancelled": 6,

        "No Show": 7,

        "Rescheduled": 8

    }


    # ==================================================
    # VALIDATE STAFF AVAILABILITY
    # ==================================================

    def validate_staff_availability(

        self,

        business_id,

        staff_id,

        appointment_date,

        start_time,

        end_time,
        exclude_appointment_id=None

    ):

        if not staff_id or staff_id == "unassigned":

            return True


        staff = self.staff_repository.get_by_id(

            staff_id,

            business_id

        )


        if not staff:

            raise ValueError(
                "Selected staff member was not found."
            )


        staff_start = staff["start_time"]

        staff_end = staff["end_time"]


        if start_time < staff_start:

            raise ValueError(
                f"Staff member starts work at {staff_start}."
            )


        if end_time > staff_end:

            raise ValueError(
                f"Staff member finishes work at {staff_end}."
            )


        conflict = self.repository.has_conflict(

            business_id,

            staff_id,

            appointment_date,

            start_time,

            end_time

        )


        if conflict:

            raise ValueError(
                "This staff member already has an appointment "
                "during this time."
            )


        return True


    # ==================================================
    # BOOK APPOINTMENT
    # ==================================================

    def book_appointment(

        self,

        business_id,

        full_name,

        phone,

        email,

        service_name,

        appointment_date,

        start_time,

        staff_id="unassigned",

        notes=""

    ):

        # ----------------------------------------------
        # CREATE / FIND CLIENT
        # ----------------------------------------------

        client_id = self.client_service.create_client(

            business_id,

            full_name,

            phone,

            email

        )


        # ----------------------------------------------
        # FIND SERVICE
        # ----------------------------------------------

        service = self.service_repository.get_by_name(

            business_id,

            service_name

        )


        if not service:

            raise ValueError(

                f"Service '{service_name}' not found."

            )


        service_id = service["service_id"]


        # ----------------------------------------------
        # SERVICE DURATION
        # ----------------------------------------------

        duration = int(

            service.get("duration") or 60

        )


        # ----------------------------------------------
        # CALCULATE END TIME
        # ----------------------------------------------

        try:

            start = datetime.strptime(

                start_time,

                "%H:%M"

            )

        except ValueError:

            raise ValueError(

                "Start time must be in HH:MM format."

            )


        end = start + timedelta(

            minutes=duration

        )


        end_time = end.strftime(

            "%H:%M"

        )


        # ----------------------------------------------
        # CHECK STAFF
        # ----------------------------------------------

        self.validate_staff_availability(

            business_id=business_id,

            staff_id=staff_id,

            appointment_date=appointment_date,

            start_time=start_time,

            end_time=end_time

        )


        # ----------------------------------------------
        # CREATE
        # ----------------------------------------------

        return self.repository.create(

            business_id=business_id,

            client_id=client_id,

            service_id=service_id,

            staff_id=staff_id,

            appointment_date=appointment_date,

            start_time=start_time,

            end_time=end_time,

            duration=duration,

            status_id=1,

            source="receptionist",

            notes=notes

        )


    # ==================================================
    # GET APPOINTMENTS
    # ==================================================

    def get_appointments(

        self,

        business_id

    ):

        return self.repository.get_by_business(

            business_id

        )


    # ==================================================
    # RESCHEDULE APPOINTMENT
    # ==================================================
    def reschedule_appointment(self, business_id, appointment_id, appointment_date, start_time, staff_id=None):
        appointment = self.repository.get_by_id(appointment_id, business_id)
        if not appointment:
            raise ValueError("Appointment was not found.")

        service = self.service_repository.get_by_id(appointment["service_id"], business_id)
        duration = int((service or {}).get("duration") or appointment.get("duration") or 60)
        start = datetime.strptime(start_time, "%H:%M")
        end_time = (start + timedelta(minutes=duration)).strftime("%H:%M")

        self.validate_staff_availability(
            business_id=business_id,
            staff_id=staff_id if staff_id is not None else (appointment.get("staff_id") or "unassigned"),
            appointment_date=appointment_date,
            start_time=start_time,
            end_time=end_time,
            exclude_appointment_id=appointment_id
        )

        rows = self.repository.update_schedule(
            appointment_id, business_id, appointment_date, start_time, end_time,
            staff_id if staff_id is not None else appointment.get("staff_id")
        )
        if rows == 0:
            raise ValueError("Appointment was not updated.")
        return self.repository.get_by_id(appointment_id, business_id)

    # ==================================================
    # UPDATE APPOINTMENT STATUS
    # ==================================================

    def update_appointment_status(

        self,

        business_id,

        appointment_id,

        status

    ):

        status = status.strip()


        # ----------------------------------------------
        # VALIDATE STATUS
        # ----------------------------------------------

        if status not in self.STATUS_MAP:

            raise ValueError(

                f"Invalid appointment status: {status}"

            )


        status_id = self.STATUS_MAP[status]


        print(
            "===================================="
        )

        print(
            "STATUS UPDATE SERVICE"
        )

        print(
            "Appointment ID:",
            appointment_id
        )

        print(
            "Status:",
            status
        )

        print(
            "Status ID:",
            status_id
        )

        print(
            "===================================="
        )


        # ----------------------------------------------
        # UPDATE DATABASE
        # ----------------------------------------------

        rows_updated = self.repository.update_status(

            appointment_id=appointment_id,

            business_id=business_id,

            status_id=status_id

        )


        # ----------------------------------------------
        # MAKE SURE APPOINTMENT EXISTS
        # ----------------------------------------------

        if rows_updated == 0:

            raise ValueError(

                "Appointment was not found or "
                "does not belong to this business."

            )


        return True