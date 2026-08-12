import re
from typing import List, Dict, Any

class BM25Searcher:
    def __init__(self):
        self.chunks = []
        self._bm25 = None
        self._initialized = False

    def _tokenize(self, text: str) -> List[str]:
        # Clean and split into alphanumeric tokens, lowercased
        text_clean = text.lower().strip()
        # Find all words
        tokens = re.findall(r'\b[a-zA-Z0-9_]+\b', text_clean)
        # Optional: remove very short tokens
        return [t for t in tokens if len(t) > 1]

    def fit(self, chunks: List[Dict[str, Any]]) -> None:
        """
        Fits the BM25 index on the text fields of the provided chunks.
        """
        if not chunks:
            self.chunks = []
            self._bm25 = None
            self._initialized = False
            return
            
        try:
            from rank_bm25 import BM25Okapi
            
            self.chunks = chunks
            tokenized_corpus = [self._tokenize(chunk["text"]) for chunk in chunks]
            
            print(f"Building BM25 index with {len(chunks)} chunks...")
            self._bm25 = BM25Okapi(tokenized_corpus)
            self._initialized = True
            print("BM25 index built successfully.")
        except ImportError:
            raise ImportError(
                "The 'rank_bm25' package is required for keyword search. "
                "Please run 'pip install rank_bm25'."
            )

    def search(self, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        """
        Scores the corpus against the query and returns top matches.
        """
        if not self._initialized or not self._bm25:
            return []
            
        query_tokens = self._tokenize(query)
        if not query_tokens:
            # Return first few chunks if query tokens are empty
            return [{"text": c["text"], "metadata": c["metadata"], "score": 0.0} for c in self.chunks[:limit]]
            
        scores = self._bm25.get_scores(query_tokens)
        
        # Zip chunks with scores and sort
        scored_chunks = []
        for chunk, score in zip(self.chunks, scores):
            if score > 0: # Only return items with a non-zero match score
                scored_chunks.append({
                    "text": chunk["text"],
                    "metadata": chunk["metadata"],
                    "score": float(score)
                })
                
        # Sort descending by score
        scored_chunks.sort(key=lambda x: x["score"], reverse=True)
        return scored_chunks[:limit]

if __name__ == "__main__":
    # Small test stub
    print("Testing BM25Searcher class import...")
    searcher = BM25Searcher()
    print("BM25Searcher class initialized.")
