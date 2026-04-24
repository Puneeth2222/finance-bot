from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from chatbot.financial_agent import FinancialChatbot
from database.models import create_tables
from rag.vector_store import FinancialRAG

app = FastAPI(title="Financial Chatbot API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
chatbot = FinancialChatbot()
rag = FinancialRAG()

class ChatRequest(BaseModel):
    message: str
    chat_history: Optional[List[dict]] = []

class ChatResponse(BaseModel):
    response: str
    status: str = "success"

@app.on_event("startup")
async def startup_event():
    """Initialize database and RAG system"""
    create_tables()
    rag.initialize_compliance_data()

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    """Main chat endpoint"""
    try:
        response = chatbot.chat(request.message, request.chat_history)
        return ChatResponse(response=response)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "message": "Financial Chatbot API is running"}

@app.post("/add_compliance_doc")
async def add_compliance_document(content: str, source: str, doc_type: str = "compliance"):
    """Add new compliance document to RAG system"""
    try:
        rag.add_documents([{
            "content": content,
            "source": source,
            "type": doc_type
        }])
        return {"status": "success", "message": "Document added successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)