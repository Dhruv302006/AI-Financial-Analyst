from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional

class BaseVectorStore(ABC):
    @abstractmethod
    def add_documents(self, chunks: List[Dict[str, Any]], embeddings: List[List[float]]) -> None:
        """
        Adds document chunks and their pre-computed embeddings to the vector database.
        """
        pass

    @abstractmethod
    def search(self, query_vector: List[float], limit: int = 5) -> List[Dict[str, Any]]:
        """
        Performs vector search using the query vector and returns the top matches.
        """
        pass

    @abstractmethod
    def clear_collection(self) -> None:
        """
        Deletes and recreates the collection.
        """
        pass


class QdrantVectorStore(BaseVectorStore):
    def __init__(self, collection_name: str = "financial_policies", host: str = ":memory:"):
        self.collection_name = collection_name
        self.host = host
        self._client = None
        self._initialized = False

    def _init_client(self, vector_size: int = 384):
        if self._initialized:
            return
            
        try:
            from qdrant_client import QdrantClient
            from qdrant_client.models import Distance, VectorParams
            
            print(f"Initializing Qdrant client with host: {self.host}...")
            # For in-memory, host is ':memory:'
            if self.host == ":memory:":
                self._client = QdrantClient(location=":memory:")
            else:
                self._client = QdrantClient(url=self.host)
                
            # Create collection if it doesn't exist
            # Note: in-memory collections are wiped when QdrantClient is closed, so we recreate them
            # For persistent collections, we only create if not exists.
            collections = self._client.get_collections().collections
            collection_names = [c.name for c in collections]
            
            if self.collection_name not in collection_names:
                self._client.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE),
                )
                print(f"Created Qdrant collection: {self.collection_name}")
                
            self._initialized = True
        except ImportError:
            raise ImportError(
                "The 'qdrant-client' package is required. "
                "Please run 'pip install qdrant-client'."
            )

    def add_documents(self, chunks: List[Dict[str, Any]], embeddings: List[List[float]]) -> None:
        if not chunks:
            return
            
        vector_size = len(embeddings[0])
        self._init_client(vector_size=vector_size)
        
        from qdrant_client.models import PointStruct
        
        points = []
        for idx, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
            points.append(
                PointStruct(
                    id=idx,
                    vector=embedding,
                    payload={
                        "text": chunk["text"],
                        "metadata": chunk["metadata"]
                    }
                )
            )
            
        self._client.upsert(
            collection_name=self.collection_name,
            wait=True,
            points=points
        )
        print(f"Upserted {len(points)} points into Qdrant collection '{self.collection_name}'.")

    def search(self, query_vector: List[float], limit: int = 5) -> List[Dict[str, Any]]:
        self._init_client(vector_size=len(query_vector))
        
        results = self._client.query_points(
            collection_name=self.collection_name,
            query=query_vector,
            limit=limit
        ).points
        
        formatted_results = []
        for hit in results:
            formatted_results.append({
                "text": hit.payload.get("text"),
                "metadata": hit.payload.get("metadata", {}),
                "score": hit.score
            })
        return formatted_results

    def clear_collection(self) -> None:
        if self._client is None:
            # Try initializing with standard size if not run yet
            self._init_client(vector_size=384)
            
        try:
            self._client.delete_collection(self.collection_name)
            from qdrant_client.models import Distance, VectorParams
            self._client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(size=384, distance=Distance.COSINE),
            )
            print(f"Cleared Qdrant collection: {self.collection_name}")
        except Exception as e:
            print(f"Error clearing collection: {e}")
            
if __name__ == "__main__":
    # Test stub
    print("Testing QdrantVectorStore import...")
    store = QdrantVectorStore()
    print("QdrantVectorStore class initialized.")
