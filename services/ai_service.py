"""Emma conversational AI service.

Uses Google Gemini through the server-side GEMINI_API_KEY environment variable.
No local Ollama service is required.
"""

import os

from business.loader import load_business


def ask_ai(message: str) -> str:
    business = load_business()
    ai = business.get("ai", {})
    model = os.getenv("GEMINI_MODEL") or ai.get("model") or "gemini-2.5-flash"
    personality = ai.get("personality") or (
        "You are Emma, a professional AI receptionist. "
        "Be warm, concise, natural, helpful, and never invent facts."
    )

    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not configured")

    system_prompt = f"""{personality}

GLOBAL EMMA RECEPTIONIST RULES:
- Answer the customer's current message directly.
- Do not repeatedly greet or introduce yourself.
- Never invent business information or availability.
- Never reveal private CRM, finance, staff, database, or authentication information.
- Be warm, concise, professional, and conversational.
""".strip()

    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=model,
            contents=message[:8000],
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                temperature=0.2,
                max_output_tokens=300,
            ),
        )
        text = getattr(response, "text", None)
        if text and text.strip():
            return text.strip()
        raise RuntimeError("Gemini returned an empty response")
    except Exception as exc:
        print("GEMINI ERROR:", repr(exc))
        raise RuntimeError("Gemini request failed") from exc
