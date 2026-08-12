from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional

class BaseLLMProvider(ABC):
    @abstractmethod
    def generate(self, prompt: str, system_instruction: Optional[str] = None, temperature: float = 0.2) -> str:
        """
        Sends a single prompt to the LLM and returns the text response.
        """
        pass

    @abstractmethod
    def chat(self, messages: List[Dict[str, str]], temperature: float = 0.2) -> str:
        """
        Sends a conversation message list and returns the text response.
        """
        pass

    @abstractmethod
    def generate_structured(self, prompt: str, response_schema: Any, system_instruction: Optional[str] = None, temperature: float = 0.1) -> Dict[str, Any]:
        """
        Generates a JSON response matching the provided Pydantic or dict schema.
        """
        pass
