from typing import List, Dict, Any

class CrossEncoderReranker:
    def __init__(self, model_name: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"):
        self.model_name = model_name
        self._model = None

    def _init_model(self):
        if self._model is not None:
            return
            
        try:
            import torch
            torch.set_num_threads(1)
            from sentence_transformers import CrossEncoder
            print(f"Loading local Cross-Encoder reranking model: {self.model_name}...")
            self._model = CrossEncoder(self.model_name, device="cpu")
            print("Cross-Encoder model loaded successfully.")
        except ImportError:
            raise ImportError(
                "The 'sentence-transformers' package is required for Cross-Encoder reranking. "
                "Please run 'pip install sentence-transformers'."
            )

    def rerank(self, query: str, candidates: List[Dict[str, Any]], limit: int = 5) -> List[Dict[str, Any]]:
        """
        Deduplicates candidate chunks and reranks them against the query using a Cross-Encoder.
        Returns the top 'limit' candidates sorted by descending relevance.
        """
        if not candidates:
            return []
            
        self._init_model()
        
        # 1. Deduplicate candidates by text
        seen_texts = set()
        unique_candidates = []
        for cand in candidates:
            text = cand["text"]
            if text not in seen_texts:
                seen_texts.add(text)
                unique_candidates.append(cand)
                
        if not unique_candidates:
            return []
            
        # 2. Build input pairs (query, text) for CrossEncoder
        pairs = [[query, cand["text"]] for cand in unique_candidates]
        
        # 3. Compute relevance scores
        # CrossEncoder returns higher scores for more relevant documents (raw logits/sigmoid scores)
        scores = self._model.predict(pairs, convert_to_numpy=True)
        
        # 4. Attach scores and sort
        reranked_results = []
        for cand, score in zip(unique_candidates, scores):
            reranked_results.append({
                "text": cand["text"],
                "metadata": cand["metadata"],
                "rerank_score": float(score),
                "original_vector_score": cand.get("score") # Keep original score if it was vector
            })
            
        # Sort descending by rerank score
        reranked_results.sort(key=lambda x: x["rerank_score"], reverse=True)
        return reranked_results[:limit]

if __name__ == "__main__":
    # Test stub
    print("Testing CrossEncoderReranker class import...")
    reranker = CrossEncoderReranker()
    print("CrossEncoderReranker class initialized.")
