from database.service_repository import ServiceRepository


class ServiceService:

    def __init__(self):
        self.repository = ServiceRepository()

    # ---------------------------------------
    # Create Service
    # ---------------------------------------

    def create_service(
        self,
        business_id,
        name,
        price,
        duration,
        description=""
    ):

        name = name.strip()
        description = description.strip()

        if not name:
            raise ValueError("Service name is required.")

        if price < 0:
            raise ValueError("Price cannot be negative.")

        if duration < 5:
            raise ValueError("Duration must be at least 5 minutes.")

        services = self.repository.get_by_business(business_id)

        for service in services:
            if service["name"].lower() == name.lower():
                raise ValueError("Service already exists.")

        return self.repository.create(
            business_id,
            name,
            price,
            duration,
            description
        )

    # ---------------------------------------
    # Get All Services
    # ---------------------------------------

    def get_services(self, business_id):
        return self.repository.get_by_business(business_id)

    # ---------------------------------------
    # Get One Service
    # ---------------------------------------

    def get_service(
        self,
        service_id,
        business_id
    ):
        return self.repository.get_by_service_id(
            service_id,
            business_id
        )

    # ---------------------------------------
    # Update Service
    # ---------------------------------------

    def update_service(
        self,
        service_id,
        business_id,
        name,
        price,
        duration,
        description=""
    ):

        name = name.strip()
        description = description.strip()

        if not name:
            raise ValueError("Service name is required.")

        if price < 0:
            raise ValueError("Price cannot be negative.")

        if duration < 5:
            raise ValueError("Duration must be at least 5 minutes.")

        self.repository.update(
            service_id,
            business_id,
            name,
            price,
            duration,
            description
        )

    # ---------------------------------------
    # Delete Service (Soft Delete)
    # ---------------------------------------

    def delete_service(
        self,
        service_id,
        business_id
    ):

        self.repository.delete(
            service_id,
            business_id
        )