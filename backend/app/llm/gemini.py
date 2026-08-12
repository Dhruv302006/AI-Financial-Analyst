import os
from typing import List, Dict, Any, Optional
from backend.app.llm.base import BaseLLMProvider

class GeminiProvider(BaseLLMProvider):
    def __init__(self, model: str = "gemini-1.5-flash", api_key: Optional[str] = None):
        self.model_name = model
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        self._client_initialized = False

    def _init_client(self):
        if self._client_initialized:
            return
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY is not set. Please provide it in the environment variables.")
        
        try:
            import google.generativeai as genai
            genai.configure(api_key=self.api_key)
            self.genai = genai
            self._client_initialized = True
        except ImportError:
            raise ImportError("The 'google-generativeai' package is required. Please install it using 'pip install google-generativeai'.")

    def generate(self, prompt: str, system_instruction: Optional[str] = None, temperature: float = 0.2) -> str:
        self._init_client()
        config = self.genai.GenerationConfig(temperature=temperature)
        model = self.genai.GenerativeModel(
            model_name=self.model_name,
            system_instruction=system_instruction
        )
        response = model.generate_content(prompt, generation_config=config)
        return response.text

    def chat(self, messages: List[Dict[str, str]], temperature: float = 0.2) -> str:
        self._init_client()
        # Convert messages to Gemini format: {'role': 'user'|'model', 'parts': [str]}
        gemini_messages = []
        system_instructions = []
        
        for msg in messages:
            role = msg["role"]
            content = msg["content"]
            if role == "system":
                system_instructions.append(content)
            else:
                # Gemini roles are 'user' and 'model' (for assistant)
                g_role = "user" if role == "user" else "model"
                gemini_messages.append({"role": g_role, "parts": [content]})
                
        system_instruction = "\n".join(system_instructions) if system_instructions else None
        
        config = self.genai.GenerationConfig(temperature=temperature)
        model = self.genai.GenerativeModel(
            model_name=self.model_name,
            system_instruction=system_instruction
        )
        
        response = model.generate_content(gemini_messages, generation_config=config)
        return response.text

    def generate_structured(self, prompt: str, response_schema: Any, system_instruction: Optional[str] = None, temperature: float = 0.1) -> Dict[str, Any]:
        self._init_client()
        import json
        
        # We can pass response_mime_type="application/json"
        config = self.genai.GenerationConfig(
            temperature=temperature,
            response_mime_type="application/json"
        )
        
        # We can also add instructions to the prompt just in case
        schema_desc = json.dumps(response_schema) if isinstance(response_schema, dict) else str(response_schema)
        structured_prompt = (
            f"{prompt}\n\n"
            f"You MUST return a valid JSON object matching this schema:\n"
            f"{schema_desc}"
        )
        
        model = self.genai.GenerativeModel(
            model_name=self.model_name,
            system_instruction=system_instruction
        )
        
        response = model.generate_content(structured_prompt, generation_config=config)
        raw_text = response.text.strip()
        
        return json.loads(raw_text)
