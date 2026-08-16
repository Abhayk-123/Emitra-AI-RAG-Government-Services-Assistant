from fastapi import APIRouter
from app.agents.researcher import scrape_government_portal # The crawler we made earlier
from app.db.qdrant import vector_service

router = APIRouter()

@router.post("/ingest-policy")
async def ingest_policy(url: str):
    # 1. Scrape the content
    content = scrape_government_portal(url)
    
    # 2. Get the vector store
    store = vector_service.get_vector_store()
    
    # 3. Add to 'Memory'
    # In production, you'd split this text into smaller chunks first
    store.add_texts(texts=[content], metadatas=[{"source": url}])
    
    return {"message": "Policy ingested and vectorized successfully."}