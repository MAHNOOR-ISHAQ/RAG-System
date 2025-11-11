from fastapi import APIRouter, HTTPException, Body
from modules.rag_query import ask_question

router = APIRouter()

@router.post("/query")
async def query_rag(query: str = Body(..., embed=True)):
    """
    Query the RAG system for a single question.
    Returns the answer along with the formatted sources text and structured source list.
    """
    try:
        result = ask_question(query)

        return {
            "question": query,
            "answer": result.get("answer", ""),
            "sources": result.get("sources", []),          # structured list (for tables/lists)
            "sources_text": result.get("sources_text", "") # <--- ADD THIS FOR UI DISPLAY
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing query: {e}")
