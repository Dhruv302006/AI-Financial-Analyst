import os
from typing import List, Dict, Any, Optional
from backend.app.llm.base import BaseLLMProvider

class OpenAIProvider(BaseLLMProvider):
    def __init__(self, model: str = "gpt-4o-mini", api_key: Optional[str] = None):
        self.model_name = model
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self._client_initialized = False

    def _init_client(self):
        if self._client_initialized:
            return
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY is not set. Please provide it in the environment variables.")
        
        try:
            from openai import OpenAI
            self.client = OpenAI(api_key=self.api_key)
            self._client_initialized = True
        except ImportError:
            raise ImportError("The 'openai' package is required. Please install it using 'pip install openai'.")

    def generate(self, prompt: str, system_instruction: Optional[str] = None, temperature: float = 0.2) -> str:
        self._init_client()
        messages = []
        if system_instruction:
            messages.append({"role": "system", "content": system_instruction})
        messages.append({"role": "user", "content": prompt})
        
        response = self.client.chat.completions.create(
            model=self.model_name,
            messages=messages,
            temperature=temperature
        )
        return response.choices[0].message.content

    def chat(self, messages: List[Dict[str, str]], temperature: float = 0.2) -> str:
        self._init_client()
        response = self.client.chat.completions.create(
            model=self.model_name,
            messages=messages,
            temperature=temperature
        )
        return response.choices[0].message.content

    def generate_structured(self, prompt: str, response_schema: Any, system_instruction: Optional[str] = None, temperature: float = 0.1) -> Dict[str, Any]:
        self._init_client()
        import json
        
        messages = []
        if system_instruction:
            messages.append({"role": "system", "content": system_instruction})
        
        schema_desc = json.dumps(response_schema) if isinstance(response_schema, dict) else str(response_schema)
        structured_prompt = (
            f"{prompt}\n\n"
            f"You MUST return a valid JSON object matching this schema:\n"
            f"{schema_desc}"
        )
        messages.append({"role": "user", "content": structured_prompt})
        
        response = self.client.chat.completions.create(
            model=self.model_name,
            messages=messages,
            temperature=temperature,
            response_format={"type": "json_object"}
        )
        
        raw_text = response.choices[0].message.content.strip()
        return json.loads(raw_text)
