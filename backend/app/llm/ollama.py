import json
import urllib.request
import urllib.error
from typing import List, Dict, Any, Optional
from backend.app.llm.base import BaseLLMProvider

class OllamaProvider(BaseLLMProvider):
    def __init__(self, model: str = "llama3.1:8b", host: str = "http://localhost:11434"):
        self.model = model
        self.host = host

    def _call_api(self, endpoint: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        url = f"{self.host}{endpoint}"
        data = json.dumps(payload).encode("utf-8")
        
        req = urllib.request.Request(
            url, 
            data=data, 
            headers={"Content-Type": "application/json"}
        )
        
        try:
            with urllib.request.urlopen(req, timeout=300) as response:
                res_body = response.read().decode("utf-8")
                # Ollama responses can be stream or full. We use stream=False.
                return json.loads(res_body)
        except urllib.error.URLError as e:
            raise RuntimeError(
                f"Ollama connection error. Ensure Ollama is running at {self.host} and the model '{self.model}' is installed. Details: {e}"
            )

    def generate(self, prompt: str, system_instruction: Optional[str] = None, temperature: float = 0.2) -> str:
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_ctx": 8192
            }
        }
        if system_instruction:
            payload["system"] = system_instruction
            
        res = self._call_api("/api/generate", payload)
        return res.get("response", "")

    def chat(self, messages: List[Dict[str, str]], temperature: float = 0.2) -> str:
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_ctx": 8192
            }
        }
        res = self._call_api("/api/chat", payload)
        return res.get("message", {}).get("content", "")

    def generate_structured(self, prompt: str, response_schema: Any, system_instruction: Optional[str] = None, temperature: float = 0.1) -> Dict[str, Any]:
        """
        Sends the prompt with explicit JSON formatting instructions. Uses Ollama's format='json' 
        parameter to force JSON output from the model.
        """
        # Inject JSON schema requirements into system prompt or prompt
        schema_desc = json.dumps(response_schema) if isinstance(response_schema, dict) else str(response_schema)
        
        structured_prompt = (
            f"{prompt}\n\n"
            f"IMPORTANT: You MUST respond with a single valid JSON object that strictly adheres to the following JSON Schema structure:\n"
            f"{schema_desc}\n"
            f"Do not include any chat formatting, introductory text, markdown wrappers, or explanation. Only return the raw JSON content."
        )
        
        payload = {
            "model": self.model,
            "prompt": structured_prompt,
            "format": "json",
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_ctx": 8192
            }
        }
        if system_instruction:
            payload["system"] = system_instruction
            
        res = self._call_api("/api/generate", payload)
        raw_text = res.get("response", "").strip()
        
        # Strip markdown code blocks if the model wrapped it anyway
        if raw_text.startswith("```"):
            # strip markdown wraps
            lines = raw_text.splitlines()
            if lines[0].startswith("```"):
                lines = lines[1:]
            if lines and lines[-1].startswith("```"):
                lines = lines[:-1]
            raw_text = "\n".join(lines).strip()
            
        try:
            return json.loads(raw_text)
        except json.JSONDecodeError as e:
            # Fallback block: attempt to extract JSON using regex
            import re
            match = re.search(r"\{.*\}", raw_text, re.DOTALL)
            if match:
                try:
                    return json.loads(match.group(0))
                except json.JSONDecodeError:
                    pass
            raise RuntimeError(f"Ollama failed to return valid JSON matching the schema. Raw output: {raw_text}. Error: {e}")

if __name__ == "__main__":
    # Test connection and generation briefly
    print("Testing Ollama client class import...")
    ollama = OllamaProvider()
    print("Ollama class instantiated successfully.")
