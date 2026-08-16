import os
from qdrant_client import QdrantClient, models
from langchain_qdrant import QdrantVectorStore, FastEmbedSparse, RetrievalMode
from langchain_openai import OpenAIEmbeddings

class VectorService:
    def __init__(self):
        self.client = QdrantClient(url=os.getenv("QDRANT_URL", "http://localhost:6333"))
        self.collection_name = "gov_policies"
        self.embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
        # Sparse embeddings help with specific keywords like "Scheme ID" or "Jaipur"
        self.sparse_embeddings = FastEmbedSparse(model_name="Qdrant/bm25")

    def init_collection(self):
        """Creates the collection if it doesn't exist."""
        if not self.client.collection_exists(self.collection_name):
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=models.VectorParams(size=1536, distance=models.Distance.COSINE),
                sparse_vectors_config={
                    "text": models.SparseVectorParams()
                }
            )
            print(f"Collection '{self.collection_name}' initialized.")

    def get_vector_store(self):
        return QdrantVectorStore(
            client=self.client,
            collection_name=self.collection_name,
            embedding=self.embeddings,
            sparse_embedding=self.sparse_embeddings,
            retrieval_mode=RetrievalMode.HYBRID
        )

vector_service = VectorService()