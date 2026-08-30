import os

from .base import AIProvider


class GeminiProvider(AIProvider):
    def __init__(self, model: str):
        self.model = model or os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

    def generate_response(self, message: str, system_prompt: str) -> str:
        api_key = os.getenv("GEMINI_API_KEY", "").strip()
        if not api_key:
            raise RuntimeError("GEMINI_API_KEY is not configured")

        from google import genai
        from google.genai import types

        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=self.model,
            contents=message[:8000],
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                temperature=0.2,
                max_output_tokens=300,
            ),
        )
        text = getattr(response, "text", None)
        if not text or not text.strip():
            raise RuntimeError("Gemini returned an empty response")
        return text.strip()
