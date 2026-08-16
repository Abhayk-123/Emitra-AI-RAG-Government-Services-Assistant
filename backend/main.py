import os
import warnings
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from qdrant_client import QdrantClient
from langchain_google_genai import GoogleGenerativeAIEmbeddings, ChatGoogleGenerativeAI
from langchain_qdrant import QdrantVectorStore

# Hide warnings to keep your terminal clean
warnings.filterwarnings("ignore", category=UserWarning)

load_dotenv()

# Initialize the API Server (ONLY ONCE!)
app = FastAPI(title="Emitra AI Agent API")

# Add the CORS block directly after initialization
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],      # Allows your HTML/React frontend to connect
    allow_credentials=False,  # Must be False when origins is "*"
    allow_methods=["*"],
    allow_headers=["*"],
)

# Define what the frontend will send to us
class ChatRequest(BaseModel):
    question: str

@app.post("/chat")
async def chat_with_bot(request: ChatRequest):
    print(f"🗣️ User asked: {request.question}")

    # 1. Connect to our Gemini Embeddings and Qdrant Database
    embeddings = GoogleGenerativeAIEmbeddings(model="gemini-embedding-001")
    client = QdrantClient(url=os.getenv("QDRANT_URL", "http://localhost:6333"))
    
    # Notice we are using the exact collection name you successfully built earlier!
    vector_store = QdrantVectorStore(
        client=client,
        collection_name="gov_policies_v3",
        embedding=embeddings
    )

    # 2. SEARCH: Find the top 3 most relevant paragraphs from the database
    search_results = vector_store.similarity_search(request.question, k=40)
    
    # Combine the found paragraphs into one big string of text
    context = "\n\n".join([doc.page_content for doc in search_results])

    # 3. GENERATE: Pass the found text to Gemini's chat model
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash") # The fast conversational model
    
    # 🧠 THE SMART PROMPT: Handles both casual chat and strict policy questions
    prompt = f"""
    You are Emitra AI, a helpful and expert assistant for Indian citizens navigating government policies. 
    
    Database Context:
    {context}
    
    User Input:
    {request.question}
    
    Instructions:
    1. If the user is just saying hello, asking who you are, or making casual conversation (like "ok", "hi", "what are you doing"), reply naturally and friendly. Do not use the fallback message. Tell them you are Emitra AI and you can help with government policies.
    2. If the user asks a question about what information you have, tell them you can answer questions based on the official documents loaded into your database.
    3. If the user asks a specific question about a policy, scheme, or government action, answer it based ONLY on the Database Context provided above.
    4. If they ask a specific policy question and the answer is NOT in the Database Context, say "I don't have information about that in my current database."
    """

    print(" Asking Gemini for the final answer...")
    response = llm.invoke(prompt)

    # 4. Return the AI's answer and the source link to the frontend
    return {
        "answer": response.content,
        "sources": list(set([doc.metadata.get("source") for doc in search_results]))
    }

# Fallback to run the server directly if needed
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)