import json
from pathlib import Path

PROFILE_PATH = Path(__file__).parent / "profiles" / "default.json"


def load_business():
    with open(PROFILE_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def get_service(service_name: str):
    business = load_business()

    for service in business["services"]:
        if service["name"].lower() == service_name.lower():
            return service

    return None