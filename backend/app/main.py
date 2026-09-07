import os
import sqlite3
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any, Optional

from backend.app.config import get_llm_provider, LLM_PROVIDER, OLLAMA_MODEL
from backend.app.agent.orchestrator import AgentOrchestrator
from backend.app.rag.indexer import PolicyRAGService
from backend.app.db_service import DB_PATH
from backend.app.ml_service import JSON_PATH

app = FastAPI(title="AI Financial Analyst API")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In development, allow all origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global variables holding active services
ACTIVE_PROVIDER_NAME = LLM_PROVIDER
ACTIVE_OLLAMA_MODEL = OLLAMA_MODEL

rag_service = PolicyRAGService()

import threading    # the setup of the rag pipeline in exc in deff thread
def run_startup_indexing():
    try:
        print("Pre-indexing RAG documents on startup (background)...")
        rag_service.index_documents()
    except Exception as e:
        print(f"WARNING: Startup RAG indexing failed: {e}")

threading.Thread(target=run_startup_indexing, daemon=True).start()

try:
    llm_provider = get_llm_provider(ACTIVE_PROVIDER_NAME, ACTIVE_OLLAMA_MODEL)
    orchestrator = AgentOrchestrator(llm_provider, rag_service=rag_service)
except Exception as e:
    print(f"WARNING: Failed to initialize LLM provider on start: {e}")
    orchestrator = None 

# Pydantic Schemas
class ChatRequest(BaseModel):
    query: str
    history: Optional[List[Dict[str, str]]] = []

class SettingsRequest(BaseModel):
    llm_provider: str
    ollama_model: Optional[str] = None

@app.post("/api/chat")
async def chat_endpoint(request: ChatRequest):
    global orchestrator
    if not orchestrator:
        # Try initializing again if it failed on startup
        try:
            llm_provider = get_llm_provider(ACTIVE_PROVIDER_NAME, ACTIVE_OLLAMA_MODEL)
            orchestrator = AgentOrchestrator(llm_provider, rag_service=rag_service)
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"LLM Provider not initialized: {e}")
            
    res = orchestrator.query(request.query, request.history)
    return res

@app.get("/api/status")
async def status_endpoint():
    # 1. Check DB row counts
    db_counts = {}
    if os.path.exists(DB_PATH):
        try:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            for t in ["users", "wallets", "transactions", "transaction_metadata", "ledger_entries"]:
                cursor.execute(f"SELECT COUNT(*) FROM {t}")
                db_counts[t] = cursor.fetchone()[0]
            conn.close()
        except Exception:
            db_counts = {"error": "Failed to read database counts."}
    else:
        db_counts = {"status": "Database not found. Please run setup_all.py."}
        
    # 2. Check RAG chunks count
    rag_chunks = len(rag_service.all_chunks)
    
    # 3. Check ML summary file
    ml_summary_exists = os.path.exists(JSON_PATH)
    
    return {
        "llm_provider": ACTIVE_PROVIDER_NAME,
        "ollama_model": ACTIVE_OLLAMA_MODEL if ACTIVE_PROVIDER_NAME == "ollama" else None,
        "database_connected": os.path.exists(DB_PATH),
        "db_record_counts": db_counts,
        "indexed_rag_chunks": rag_chunks,
        "ml_analytics_loaded": ml_summary_exists
    }

@app.get("/api/sources")
async def sources_endpoint():
    """Returns a list of policy files and their contents."""
    kb_dir = rag_service.kb_dir
    if not os.path.exists(kb_dir):
        return {"files": []}
        
    files_list = []
    for f in os.listdir(kb_dir):
        if f.endswith(".md"):
            path = os.path.join(kb_dir, f)
            with open(path, "r", encoding="utf-8") as file:
                content = file.read()
            # Extract main title (first H1 line)
            title = f
            for line in content.splitlines():
                if line.startswith("# "):
                    title = line.replace("# ", "").strip()
                    break
            files_list.append({
                "filename": f,
                "title": title,
                "content": content
            })
            
    return {"files": files_list}

@app.post("/api/reindex")
async def reindex_endpoint():
    """Triggers RAG index re-build."""
    res = rag_service.index_documents()
    return res

@app.post("/api/settings")
async def settings_endpoint(request: SettingsRequest):
    global ACTIVE_PROVIDER_NAME, ACTIVE_OLLAMA_MODEL, orchestrator
    
    provider_name = request.llm_provider.lower().strip()
    if provider_name not in ["ollama"]:
        raise HTTPException(status_code=400, detail=f"Unsupported provider: '{provider_name}'. Only local Ollama is supported.")
        
    ACTIVE_PROVIDER_NAME = provider_name
    if request.ollama_model:
        ACTIVE_OLLAMA_MODEL = request.ollama_model
        # Temporarily override in env variable
        os.environ["OLLAMA_MODEL"] = ACTIVE_OLLAMA_MODEL
        
    os.environ["LLM_PROVIDER"] = ACTIVE_PROVIDER_NAME
    
    # Reinitialize orchestrator
    try:
        provider = get_llm_provider(ACTIVE_PROVIDER_NAME, ACTIVE_OLLAMA_MODEL)
        orchestrator = AgentOrchestrator(provider, rag_service=rag_service)
        return {
            "success": True,
            "message": f"LLM provider successfully switched to {ACTIVE_PROVIDER_NAME}.",
            "status": {
                "llm_provider": ACTIVE_PROVIDER_NAME,
                "ollama_model": ACTIVE_OLLAMA_MODEL if ACTIVE_PROVIDER_NAME == "ollama" else None
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to switch provider: {e}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.app.main:app", host="0.0.0.0", port=8000, reload=True)
