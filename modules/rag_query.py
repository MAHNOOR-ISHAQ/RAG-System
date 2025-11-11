from modules.vector_utils import embedder, index
from modules.llm_utils import ask_llama

def ask_question(query, top_k=5):
    """
    Ask a single query to the RAG system.
    Returns:
        dict: {
            "answer": str,
            "sources": list of {"source": str, "page": str, "snippet": str, "score": float},
            "sources_text": str  
        }
    """
    if not query or query.strip() == "":
        return {"answer": " Please enter a question.", "sources": [], "sources_text": ""}

    print(f"\n🔹 Question: {query}")

   
    query_embedding = embedder.encode([query])

    
    results = index.query(
        vector=query_embedding[0].tolist(),
        top_k=top_k,
        include_metadata=True
    )

    matches = results.get("matches", [])
    if not matches:
        print("No matches found in documents.")
        return {"answer": "No relevant data found.", "sources": [], "sources_text": ""}

 
    context = "\n\n".join(match["metadata"].get("text", "") for match in matches)
    sources_set = set(match["metadata"].get("source", "Unknown") for match in matches)
    source_list = ", ".join(sources_set)

    prompt = f"""You are an expert answering questions based ONLY on the provided context from these documents: {source_list}.
Be concise and factual. If unsure, say "Not found in document."

Context:
{context}

Question: {query}

Answer:"""

  
    answer = ask_llama(prompt)
    print(f"\nAnswer: {answer}\n")

    structured_sources = []
    for i, match in enumerate(matches, 1):
        meta = match.get("metadata", {})
        snippet = meta.get("text", "")[:200]
        structured_sources.append({
            "source": meta.get("source", "Unknown"),
            "page": meta.get("page", "?"),
            "snippet": snippet,
            "score": match.get("score", 0)
        })

       
        print(f"{i}. {meta.get('source', 'Unknown')} (Page {meta.get('page', '?')}) — Score: {match.get('score', 0):.3f}\n{snippet}\n")

   
    sources_text = "\n\n".join(
        f"{i}. Source: {meta.get('source','Unknown')} (Page {meta.get('page','?')})\n"
        f"Score: {match.get('score',0):.3f}\n"
        f"Snippet: {meta.get('text','')[:300]}..."
        for i, match in enumerate(matches, 1)
        for meta in [match.get("metadata", {})]
    )

    
    return {
        "answer": answer,
        "sources": structured_sources,
        "sources_text": sources_text   # <-- UI DISPLAY STRING
    }
