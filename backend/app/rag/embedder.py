from typing import List

class LocalEmbedder:
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.model_name = model_name
        self._model = None

    def _init_model(self):
        if self._model is not None:
            return
            #The Guardrail: if self._model is not None: return 
            # ensures that if you process 1,000 chunks, 
            # the model is only loaded into memory once
        try:
            import torch
            torch.set_num_threads(1)
            from sentence_transformers import SentenceTransformer
            print(f"Loading local embedding model: {self.model_name}...")
            self._model = SentenceTransformer(self.model_name, device="cpu")
            print("Embedding model loaded successfully.")
        except ImportError:
            raise ImportError(
                "The 'sentence-transformers' package is required for local embeddings. "
                "Please run 'pip install sentence-transformers'."
            )

    def embed_query(self, text: str) -> List[float]:
        self._init_model()
        vector = self._model.encode(text, convert_to_numpy=True)
        return vector.tolist()

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        self._init_model()
        vectors = self._model.encode(texts, convert_to_numpy=True)
        return vectors.tolist()

if __name__ == "__main__":
    emb = LocalEmbedder()
    # Simple self-test
    try:
        vec = emb.embed_query("Hello world")
        print("Embedded successfully, vector size:", len(vec))
    except Exception as e:
        print("Self-test note:", e)
