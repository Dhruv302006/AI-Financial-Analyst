import os
from typing import Optional
from backend.app.llm.base import BaseLLMProvider
from backend.app.llm.ollama import OllamaProvider

# Load environment variables manually to stay zero-dependency
def load_dotenv():
    for path in [".env", "../.env", "backend/.env"]:
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#") and "=" in line:
                        k, v = line.split("=", 1)
                        v = v.strip().strip("'").strip('"')
                        os.environ[k.strip()] = v
            break

load_dotenv()

LLM_PROVIDER = os.getenv("LLM_PROVIDER", "ollama").lower().strip()
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.1:8b").strip()
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434").strip()

def get_llm_provider(provider_name: Optional[str] = None, model_name: Optional[str] = None) -> BaseLLMProvider:
    """
    Returns an instance of BaseLLMProvider. Sticking entirely to local Ollama.
    """
    name = (provider_name or LLM_PROVIDER).lower().strip()
    model = model_name or OLLAMA_MODEL
    
    if name == "ollama":
        return OllamaProvider(model=model, host=OLLAMA_HOST)
    else:
        raise ValueError(f"Unsupported LLM provider: '{name}'. Only 'ollama' is supported in this deployment.")

if __name__ == "__main__":
    print(f"Loaded config: PROVIDER={LLM_PROVIDER}, OLLAMA_MODEL={OLLAMA_MODEL}")
    try:
        prov = get_llm_provider()
        print(f"Successfully configured provider: {type(prov).__name__}")
    except Exception as e:
        print(f"Config self-test warning: {e}")
