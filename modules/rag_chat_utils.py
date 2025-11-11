# modules/rag_chat_utils.py

from modules.vector_utils import embedder, index
from modules.llm_utils import ask_llama

MAX_HISTORY = 10  

def retrieve_context_from_pinecone(query: str, top_k: int = 5):
    
    query_embedding = embedder.encode([query])[0].tolist()
    search_results = index.query(vector=query_embedding, top_k=top_k, include_metadata=True)

    matches = search_results.get("matches", [])
    context_texts = [m["metadata"]["text"] for m in matches if "metadata" in m]
    context = "\n\n---\n\n".join(context_texts) if context_texts else "No relevant context found."

    return context, matches

def build_prompt(query, history, context):
    """Build a prompt for the LLM including conversation history and context."""
    conversation_text = ""

    recent_history = history[-MAX_HISTORY:]
    for m in recent_history:
        prefix = "User:" if m["role"] == "user" else "Assistant:"
        conversation_text += f"{prefix} {m['content']}\n"

    prompt = (
        "You are a helpful assistant. Use the following context to answer the question accurately.\n\n"
        f"Context:\n{context}\n\n"
        f"Conversation so far:\n{conversation_text}\n"
        "Answer the latest question thoughtfully and clearly."
    )
    return prompt

def chat_with_rag(query: str, history: list[dict] = None):
    
    history = history or []

   
    history.append({"role": "user", "content": query})

 
    context, matches = retrieve_context_from_pinecone(query)

    prompt = build_prompt(query, history, context)


    answer = ask_llama(prompt)

    history.append({"role": "assistant", "content": answer})

    return {
        "query": query,
        "answer": answer,
        "context_used": len(matches),
        "matches": [
            {"source": m["metadata"].get("source", ""), "page": m["metadata"].get("page", "")}
            for m in matches
        ],
        "history": history
    }
