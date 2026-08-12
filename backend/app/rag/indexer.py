import os
from typing import List, Dict, Any, Optional

from backend.app.rag.chunker import Chunker
from backend.app.rag.embedder import LocalEmbedder
from backend.app.rag.vector_store import QdrantVectorStore
from backend.app.rag.keyword_search import BM25Searcher
from backend.app.rag.reranker import CrossEncoderReranker

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
KB_DIR = os.path.join(BASE_DIR, "data", "knowledge_base")

class PolicyRAGService:
    def __init__(self, kb_dir: str = KB_DIR, qdrant_host: str = ":memory:"):
        self.kb_dir = kb_dir
        self.chunker = Chunker()
        self.embedder = LocalEmbedder()
        self.vector_store = QdrantVectorStore(host=qdrant_host)
        self.bm25_searcher = BM25Searcher()
        self.reranker = CrossEncoderReranker()
        
        self.all_chunks = []
        self._indexed = False

    def index_documents(self) -> dict:
        """
        Loads all markdown policies from the knowledge base, splits them,
        embeds chunks, stores them in Qdrant, and indexes them in BM25.
        """
        print(f"Starting RAG indexing from folder: {self.kb_dir}...")
        if not os.path.exists(self.kb_dir):
            return {"success": False, "error": f"Knowledge base directory '{self.kb_dir}' does not exist. Run setup_all.py first."}
            
        markdown_files = [
            os.path.join(self.kb_dir, f) 
            for f in os.listdir(self.kb_dir) 
            if f.endswith(".md") or f.endswith(".txt")
        ]
        
        if not markdown_files:
            return {"success": False, "error": "No documents found in knowledge base."}
            
        # 1. Chunk all documents
        chunks = []
        for file_path in markdown_files:
            try:
                doc_chunks = self.chunker.chunk_document(file_path)
                chunks.extend(doc_chunks)
                print(f"Chunked {os.path.basename(file_path)}: Created {len(doc_chunks)} chunks.")
            except Exception as e:
                print(f"ERROR: Failed to chunk {file_path}: {e}")
                
        if not chunks:
            return {"success": False, "error": "Zero chunks generated from documents."}
            
        self.all_chunks = chunks
        
        # 2. Embed chunks
        print(f"Generating embeddings for {len(chunks)} chunks...")
        texts = [chunk["text"] for chunk in chunks]
        embeddings = self.embedder.embed_documents(texts)
        
        # 3. Add to Qdrant Vector Store
        self.vector_store.clear_collection()
        self.vector_store.add_documents(chunks, embeddings)
        
        # 4. Add to BM25 Index
        self.bm25_searcher.fit(chunks)
        
        self._indexed = True
        print("RAG indexing completed successfully.")
        return {
            "success": True,
            "document_count": len(markdown_files),
            "chunk_count": len(chunks)
        }

    def search(self, query: str, limit: int = 3) -> List[Dict[str, Any]]:
        """
        Performs Hybrid Search (Vector + BM25) and applies Cross-Encoder reranking.
        """
        if not self._indexed or not self.all_chunks:
            # Try to auto-index if not done yet
            res = self.index_documents()
            if not res.get("success"):
                print("WARNING: Search triggered but RAG index is empty.")
                return []
                
        # 1. Vector Search (Retrieve top 10)
        query_vector = self.embedder.embed_query(query)
        vector_results = self.vector_store.search(query_vector, limit=10)
        
        # 2. Keyword Search (Retrieve top 10)
        bm25_results = self.bm25_searcher.search(query, limit=10)
        
        # 3. Combine candidates
        candidates = vector_results + bm25_results
        
        # 4. Rerank candidates down to target limit
        reranked = self.reranker.rerank(query, candidates, limit=limit)
        
        return reranked

if __name__ == "__main__":
    # Test RAG indexing & search
    rag = PolicyRAGService()
    try:
        status = rag.index_documents()
        print("Indexing Status:", status)
        
        if status["success"]:
            print("\nTesting Hybrid Search...")
            results = rag.search("What is dinner limit?")
            print(f"Found {len(results)} search results.")
            for i, res in enumerate(results):
                print(f"\nResult {i+1} [Score: {res['rerank_score']:.4f}]:")
                print("Metadata:", res["metadata"])
                print("Snippet:\n", res["text"][:180] + "...")
    except Exception as e:
        print("Self-test error:", e)
