from ollama import chat

from .base import AIProvider


class OllamaProvider(AIProvider):

    def __init__(self, model: str):
        self.model = model

    def generate_response(
        self,
        message: str,
        system_prompt: str
    ) -> str:

        response = chat(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": message
                }
            ],
            options={
                "temperature": 0.1,
                "num_predict": 80,
                "top_p": 0.8,
                "top_k": 20
            }
        )

        return response["message"]["content"]