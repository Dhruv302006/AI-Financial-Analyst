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


"""
The Problem: If you hardcode OpenAI's specific code into your app,
 and next month you want to switch to a cheaper local model (like Llama 3) or Google Gemini,
   you would have to rewrite your entire application.

The Solution: You make your app talk only to this BaseLLMProvider blueprint. 
Then, you can write separate classes (like OpenAIProvider or GeminiProvider) 
that follow this blueprint. If you want to switch AI models, you just swap the provider class, 
and the rest of your app doesn't have to change a single line of code.
"""