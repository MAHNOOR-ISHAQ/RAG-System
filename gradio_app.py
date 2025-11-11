import gradio as gr
import requests
import os
#API_BASE = os.getenv("FASTAPI_URL", "http://api:8000")

API_BASE = "http://127.0.0.1:8000"  

# --- LIST FILES FUNCTION ---
def list_files_in_data():
    try:
        res = requests.get(f"{API_BASE}/list/list_files")
        data = res.json()
        if "error" in data:
            return f"❌ Error: {data['error']}"
        files = data.get("files", [])
        if not files:
            return "📂 No files found."
        return "\n".join(files)
    except Exception as e:
        return f"⚠️ Exception: {e}"

# --- DELETE FILE FUNCTION ---
def delete_file(filename):
    if not filename or filename.strip() == "":
        return "⚠️ Please enter a filename."
    try:
        res = requests.delete(f"{API_BASE}/delete/delete/{filename}")
        data = res.json()
        if "detail" in data:
            return f"❌ {data['detail']}"
        return f"✅ {data['message']}"
    except Exception as e:
        return f"⚠️ Exception: {e}"

# --- UPLOAD FILE FUNCTION ---
def upload_file_to_backend(file):
    if file is None:
        return "⚠️ Please select a file to upload."
    try:
        with open(file.name, "rb") as f:
            files = {"file": (file.name, f)}
            res = requests.post(f"{API_BASE}/upload/upload", files=files)
            data = res.json()
        if "detail" in data:
            return f"❌ {data['detail']}"
        return f"✅ {data['message']} (Pages Detected: {data.get('pages_detected', '?')})"
    except Exception as e:
        return f"⚠️ Exception: {e}"

# --- EMBED NEW FILES FUNCTION ---
def embed_new_files():
    try:
        res = requests.post(f"{API_BASE}/embed/embed")
        data = res.json()
        if "message" in data:
            return f"✅ {data['message']} (Files Embedded: {data.get('count', 0)})"
        return data
    except Exception as e:
        return f"⚠️ Exception: {e}"

# --- QUERY RAG FUNCTION ---
def ask_rag(question):
    """
    Ask a single query to the RAG system.
    Returns both the answer and the sources used.
    """
    if not question or question.strip() == "":
        return "⚠️ Please enter a question.", ""

    try:
        payload = {"query": question}
        res = requests.post(f"{API_BASE}/query/query", json=payload)
        data = res.json()

        answer = data.get("answer", "No answer returned.")
        sources = data.get("sources", [])

       
        if sources:
            formatted_sources = []
            for s in sources:
                source_name = s.get("source", "Unknown source")
                page_num = s.get("page", "?")
                formatted_sources.append(f"📄 {source_name} (Page {page_num})")

            sources_text = "\n".join(formatted_sources)
        else:
            sources_text = "No sources found."

        return answer, sources_text

    except Exception as e:
        return f"⚠️ Exception: {e}", ""

# --- CHAT RAG FUNCTION ---
def chat_rag(user_message, chat_history):
    """
    Handles chat with RAG system.
    Inputs:
        user_message: str, new user message
        chat_history: list of dicts [{"role":"user/assistant","content":"..."}]
    Returns:
        updated chat history, cleared input box
    """
    try:
        chat_history = chat_history or []

        # Payload to send to FastAPI: history excluding current user message
        payload = {"query": user_message, "history": chat_history}

        res = requests.post(f"{API_BASE}/chat/chat", json=payload)
        data = res.json()

        if "response" in data and "new_message" in data:
            # Append latest assistant message
            chat_history.append({"role": "user", "content": user_message})
            chat_history.append(data["new_message"])
            return chat_history, ""  # Clear input box

        return chat_history + [{"role": "assistant", "content": "⚠️ No response from server"}], ""

    except Exception as e:
        return chat_history + [{"role": "assistant", "content": f"⚠️ Exception: {e}"}], ""

# --- GRADIO UI ---
with gr.Blocks(title="RAG File Manager") as demo:

    gr.Markdown("## 📂 RAG File Browser & File Manager")

    # TAB 1 - LIST FILES
    with gr.Tab("📄 View Files"):
        btn_list = gr.Button("🔍 Show Files")
        output_list = gr.Textbox(lines=12, label="Files Found")
        btn_list.click(list_files_in_data, outputs=output_list)

    # TAB 2 - DELETE FILE
    with gr.Tab("🗑 Delete File"):
        filename_input = gr.Textbox(label="Filename to Delete")
        btn_delete = gr.Button("🗑 Delete")
        delete_output = gr.Textbox(label="Result")
        btn_delete.click(delete_file, inputs=filename_input, outputs=delete_output)

    # TAB 3 - UPLOAD FILE
    with gr.Tab("⬆ Upload File"):
        upload_input = gr.File(label="Select File to Upload")
        btn_upload = gr.Button("⬆ Upload")
        upload_output = gr.Textbox(label="Upload Status")
        btn_upload.click(upload_file_to_backend, inputs=upload_input, outputs=upload_output)

    # TAB 4 - EMBED NEW FILES
    with gr.Tab("⚙️ Embed New Files"):
        gr.Markdown("Click to process and upload **new** files in the `/data` folder to Pinecone.")
        btn_embed = gr.Button("🚀 Embed Files")
        embed_output = gr.Textbox(label="Embedding Status", lines=4)
        btn_embed.click(embed_new_files, outputs=embed_output)

    # TAB 5 - QUERY RAG
    with gr.Tab("💬 Ask Questions"):
        gr.Markdown("Ask questions based on the **embedded documents** and view sources used.")
        question_input = gr.Textbox(label="Your Question", lines=2, placeholder="Ask anything...")
        ask_btn = gr.Button("🤖 Ask")
        answer_output = gr.Textbox(label="RAG Answer", lines=6)
        sources_output = gr.Textbox(label="Sources", lines=6)

        ask_btn.click(
            ask_rag,
            inputs=question_input,
            outputs=[answer_output, sources_output]
        )

    # TAB 6 - RAG CHAT
    with gr.Tab("💬 RAG Chat"):
        gr.Markdown("Chat with your RAG system with full conversation context.")
        chatbot = gr.Chatbot(label="RAG Chat", type="messages")
        msg_input = gr.Textbox(label="Your Message", placeholder="Type your message...")
        send_btn = gr.Button("💬 Send")
        #history
        chat_state = gr.State([])  

        send_btn.click(
            chat_rag,
            inputs=[msg_input, chat_state],
            outputs=[chatbot, msg_input]
        )
        msg_input.submit(
            chat_rag,
            inputs=[msg_input, chat_state],
            outputs=[chatbot, msg_input]
        )

demo.launch()
