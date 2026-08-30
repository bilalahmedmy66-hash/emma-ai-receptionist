from abc import ABC, abstractmethod


class AIProvider(ABC):

    @abstractmethod
    def generate_response(
        self,
        message: str,
        system_prompt: str
    ) -> str:
        pass