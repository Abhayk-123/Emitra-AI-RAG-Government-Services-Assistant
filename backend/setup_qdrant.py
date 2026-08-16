import os
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams
from dotenv import load_dotenv

load_dotenv()

def create_memory():
    print(" Connecting to Qdrant Database...")
    client = QdrantClient(url=os.getenv("QDRANT_URL", "http://localhost:6333"))
    
    collection_name = "gov_policies_gemini"
    
    if client.collection_exists(collection_name=collection_name):
        print(f" Collection '{collection_name}' already exists.")
        return

    # Gemini uses 768 dimensions!
    client.create_collection(
        collection_name=collection_name,
        vectors_config=VectorParams(size=768, distance=Distance.COSINE),
    )
    
    print(f" Success: Collection '{collection_name}' has been created!")

if __name__ == "__main__":
    create_memory()