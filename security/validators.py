import re


def validate_email(email: str) -> bool:
    pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
    return re.match(pattern, email) is not None


def validate_phone(phone: str) -> bool:
    pattern = r"^[0-9]{10}$"
    return re.match(pattern, phone) is not None


def validate_name(name: str) -> bool:
    return len(name.strip()) >= 2


def validate_password(password: str) -> bool:
    """
    Password Rules:
    - Minimum 8 characters
    - One uppercase
    - One lowercase
    - One number
    - One special character
    """

    if len(password) < 8:
        return False

    if not re.search(r"[A-Z]", password):
        return False

    if not re.search(r"[a-z]", password):
        return False

    if not re.search(r"[0-9]", password):
        return False

    if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
        return False

    return True