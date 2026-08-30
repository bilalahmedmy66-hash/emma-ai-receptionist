from business.loader import load_business

booking_state = {}


def get_price(service_name: str) -> float:
    business = load_business()

    for service in business["services"]:
        if service["name"].lower() == service_name.lower():
            return service.get("price", 0)

    return 0


def list_services():
    business = load_business()

    return [s["name"] for s in business["services"]]