from database.client_repository import ClientRepository


class ClientService:

    def __init__(self):
        self.repository = ClientRepository()

    # ---------------------------------------
    # Create Client
    # ---------------------------------------

    def create_client(
        self,
        business_id,
        full_name,
        phone,
        email,
        address="",
        notes=""
    ):

        full_name = full_name.strip()
        phone = phone.strip()
        email = email.strip()

        if not full_name:
            raise ValueError("Client name is required.")

        clients = self.repository.get_by_business(business_id)

        for client in clients:

            if phone and client["phone"] == phone:
                return client["client_id"]

            if email and client["email"] == email:
                return client["client_id"]

        return self.repository.create(
            business_id,
            full_name,
            phone,
            email,
            address,
            notes
        )

    # ---------------------------------------
    # Get All Clients
    # ---------------------------------------

    def get_clients(self, business_id):
        return self.repository.get_by_business(business_id)

    # ---------------------------------------
    # Get One Client
    # ---------------------------------------

    def get_client(
        self,
        client_id,
        business_id
    ):
        return self.repository.get_by_client_id(
            client_id,
            business_id
        )

    # ---------------------------------------
    # Update Client
    # ---------------------------------------

    def update_client(
        self,
        client_id,
        business_id,
        full_name,
        phone,
        email,
        address="",
        notes=""
    ):

        self.repository.update(
            client_id,
            business_id,
            full_name,
            phone,
            email,
            address,
            notes
        )

    # ---------------------------------------
    # Delete Client
    # ---------------------------------------

    def delete_client(
        self,
        client_id,
        business_id
    ):

        self.repository.delete(
            client_id,
            business_id
        )