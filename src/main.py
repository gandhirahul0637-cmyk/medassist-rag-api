from fastapi import FastAPI, Depends
from pydantic import BaseModel
from src.security import verify_role, log_query
from src.rag_engine import ask_rag

app = FastAPI(
    title="MedAssist Healthcare RAG API",
    description="Enterprise RAG assistant for clinical operations and medical billing SOPs with RBAC & Audit Logging."
)

class QueryRequest(BaseModel):
    question: str

@app.get("/")
def health_check():
    return {"status": "online", "service": "MedAssist Healthcare RAG API"}

@app.post("/query")
def query_knowledge_base(request: QueryRequest, role: str = Depends(verify_role)):
    # 1. Record the query in audit.log
    log_query(role, request.question)
    
    # 2. Run the RAG pipeline
    result = ask_rag(request.question)
    
    return {
        "role": role,
        "answer": result["answer"],
        "sources": result["sources"]
    }