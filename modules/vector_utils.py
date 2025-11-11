import os, re
from uuid import uuid4
from sentence_transformers import SentenceTransformer
from pinecone import Pinecone, ServerlessSpec
from dotenv import load_dotenv
load_dotenv()
embedder = SentenceTransformer("all-MiniLM-L6-v2")
pc = Pinecone(api_key=os.getenv("API_KEY"))
INDEX_NAME = os.getenv("INDEX_NAME")
EMBEDDING_DIM = int(os.getenv("EMBEDDING_DIM", "384"))

if INDEX_NAME not in [idx.name for idx in pc.list_indexes()]:
    pc.create_index(name=INDEX_NAME, dimension=EMBEDDING_DIM, metric="cosine", spec=ServerlessSpec(cloud="aws", region="us-east-1"))

index = pc.Index(INDEX_NAME)


def split_text(pages_data, chunk_size=300, overlap=50, source=""):
    chunks = []
    for page_data in pages_data:
        text = re.sub(r"\s+", " ", str(page_data.get("text", "")))
        page = page_data["page"]
        for i in range(0, len(text), chunk_size - overlap):
            chunk = text[i:i + chunk_size].strip()
            if len(chunk) > 30:
                chunks.append({
                    "text": chunk,
                    "page": page,
                    "type": page_data.get("type", "Page"),
                    "source": source,
                    "sheet_name": page_data.get("sheet_name", "")
                })
    return chunks


def embed_and_upload(chunks, batch_size=100):
    print(f"Generating embeddings for {len(chunks)} chunks...")
    texts = [c["text"] for c in chunks]
    embeddings = embedder.encode(texts, show_progress_bar=True)

    vectors = [{
        "id": str(uuid4()),
        "values": embeddings[i].tolist(),
        "metadata": chunks[i]
    } for i in range(len(chunks))]

    for i in range(0, len(vectors), batch_size):
        index.upsert(vectors=vectors[i:i + batch_size])
        print(f"Uploaded batch {i // batch_size + 1}")


def process_documents(folder, loaders):
    delete_first = input("Delete old vectors before inserting new ones? (y/n): ").lower() == "y"
    if delete_first:
        index.delete(delete_all=True)
        print(" Deleted all old vectors.\n")

    for file in os.listdir(folder):
        path = os.path.join(folder, file)
        if not os.path.isfile(path):
            continue

        ext = os.path.splitext(file)[1].lower()
        print(f"\nProcessing {file}...")

        loader_func = loaders.get(ext)
        if not loader_func:
            print(f"Skipping unsupported file: {file}")
            continue

        try:
            pages = loader_func(path)
            print(f"{file} → {len(pages)} sections found.")
            chunks = split_text(pages, source=file)
            embed_and_upload(chunks)
        except Exception as e:
            print(f" Error processing {file}: {e}")
