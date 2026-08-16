import os
import warnings
from dotenv import load_dotenv
from firecrawl import FirecrawlApp
from langchain_qdrant import QdrantVectorStore
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

# Hide the harmless Pydantic warnings to keep your terminal clean
warnings.filterwarnings("ignore", category=UserWarning)

load_dotenv()

def ingest_government_data(url: str):
    print(f"Starting ingestion for: {url}")
    
    app = FirecrawlApp(api_key=os.getenv("FIRECRAWL_API_KEY"))
    
    try:
        # Scrape the website
        scrape_result = app.scrape(url, formats=['markdown'])
    except Exception as e:
        print(f" Firecrawl Error: {e}")
        return
        
    # Handle Firecrawl's response formatting
    if isinstance(scrape_result, dict):
        markdown_content = scrape_result.get('markdown')
        title = scrape_result.get('metadata', {}).get('title', 'Gov Policy')
    else:
        markdown_content = getattr(scrape_result, 'markdown', None)
        metadata = getattr(scrape_result, 'metadata', None)
        title = getattr(metadata, 'title', 'Gov Policy') if metadata else 'Gov Policy'

    if not markdown_content:
        print("Failed to scrape content.")
        return

    # Slice the text into readable chunks
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
    docs = text_splitter.create_documents(
        [markdown_content], 
        metadatas=[{"source": url, "title": title}]
    )

    print(" Generating Gemini Embeddings...")
    embeddings = GoogleGenerativeAIEmbeddings(model="gemini-embedding-001")

    # 🛠️ THE FIX: We use a brand new collection name "_v2" to bypass the locked folder
    QdrantVectorStore.from_documents(
        documents=docs,
        embedding=embeddings,
        url=os.getenv("QDRANT_URL", "http://localhost:6333"),
        collection_name="gov_policies_v3", # <--- THE MAGIC FIX
        force_recreate=False
    )

    print(f"Successfully ingested {len(docs)} chunks using Gemini into the v2 database!")

if __name__ == "__main__":
    # You can change this URL later to specific government schemes
    test_url = "https://www.buddy4study.com/" 
    ingest_government_data(test_url)