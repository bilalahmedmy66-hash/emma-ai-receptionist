"""
Emma Business Configuration
Default business profile.

Later this will be loaded from JSON or the database.
"""


DEFAULT_BUSINESS = {
    "name": "Emma Demo Business",
    "industry": "general",

    "services": {
        "consultation": {
            "price": 0,
            "duration": 30
        }
    },

    "ai": {
        "model": "gemma3:1b",
        "personality": (
            "You are a professional AI receptionist. "
            "Be friendly, concise and helpful."
        )
    },

    "booking": {
        "enabled": True
    }
}