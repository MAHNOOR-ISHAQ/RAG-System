# routes/chat_routes.py

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from modules.rag_chat_utils import chat_with_rag

router = APIRouter()

class ChatMessage(BaseModel):
    role: str  # "user" or "assistant"
    content: str

class ChatRequest(BaseModel):
    query: str
    history: list[ChatMessage] = []

@router.post("/chat")
async def chat_endpoint(req: ChatRequest):
    """
    Chat endpoint with context-aware RAG.
    Accepts:
    {
        "query": "User message",
        "history": [{"role":"user","content":"..."}, {"role":"assistant","content":"..."}]
    }
    """
    try:
        # Convert Pydantic objects to dicts
        history_dicts = [{"role": m.role, "content": m.content} for m in req.history]

        # Get response from RAG chat
        result = chat_with_rag(req.query, history_dicts)

        # Return in structured format
        return {
            "response": result["answer"],
            "new_message": {"role": "assistant", "content": result["answer"]},
            "updated_history": result["history"],
            "context_used": result["context_used"],
            "matches": result["matches"]
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
