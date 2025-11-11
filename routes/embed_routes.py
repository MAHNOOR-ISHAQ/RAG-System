from fastapi import APIRouter
import os
from modules.utils import load_metadata, mark_as_embedded
from modules.file_loaders import load_pdf, load_docx, load_pptx, load_xlsx, load_image
from modules.vector_utils import split_text, embed_and_upload  

router = APIRouter()

@router.post("/embed")
async def embed_new_files():
    data_dir = "data"
    metadata = load_metadata()
    new_files = []

    
    for filename in os.listdir(data_dir):
        if not filename.lower().endswith((".pdf", ".docx", ".pptx", ".xlsx", ".png", ".jpg", ".jpeg")):
            continue

        if filename == "metadata.json":
            continue

        if filename in metadata and metadata[filename].get("embedded"):
            continue

        file_path = os.path.join(data_dir, filename)
        new_files.append(file_path)

    if not new_files:
        return {"message": "No new files to embed."}

    # Process and embed each new file
    for file_path in new_files:
        print(f"Embedding: {file_path}")

        # Load file 
        if file_path.endswith(".pdf"):
            pages = load_pdf(file_path)
        elif file_path.endswith(".docx"):
            pages = load_docx(file_path)
        elif file_path.endswith(".pptx"):
            pages = load_pptx(file_path)
        elif file_path.endswith(".xlsx"):
            pages = load_xlsx(file_path)
        else:
            pages = load_image(file_path)

        #splitting
        chunks = split_text(pages, source=os.path.basename(file_path))

        # embed and upload in pinecone
        embed_and_upload(chunks)

        #  Mark file as embedded
        mark_as_embedded(os.path.basename(file_path))

    return {
        "message": "New files embedded and uploaded to Pinecone",
        "count": len(new_files)
    }
