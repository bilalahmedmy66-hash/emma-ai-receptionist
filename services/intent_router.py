class IntentRouter:

    def detect(self, message: str):

        msg = message.lower()

        if any(word in msg for word in [
            "appointment",
            "appointments",
            "booking",
            "book"
        ]):
            return "appointments"

        if any(word in msg for word in [
            "customer",
            "customers",
            "client",
            "clients"
        ]):
            return "customers"

        if any(word in msg for word in [
            "staff",
            "employee",
            "employees"
        ]):
            return "staff"

        if any(word in msg for word in [
            "revenue",
            "income",
            "analytics",
            "sales"
        ]):
            return "analytics"

        return "ai"