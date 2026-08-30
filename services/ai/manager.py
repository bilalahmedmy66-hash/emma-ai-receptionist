from .gemini_provider import GeminiProvider


class AIManager:
    """AI provider manager for Emma.

    Gemini is the only conversational provider used by the online-ready build.
    """

    def __init__(self, provider="gemini", model="gemini-2.5-flash"):
        self.provider = "gemini"
        self.model = model

    def generate_response(self, message: str, system_prompt: str) -> str:
        return GeminiProvider(self.model).generate_response(message, system_prompt)
