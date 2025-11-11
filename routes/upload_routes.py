# routes/upload_routes.py
from fastapi import APIRouter, UploadFile, File
import os
from modules.file_loaders import load_pdf, load_docx, load_pptx, load_xlsx, load_image

router = APIRouter()

@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    """Upload a document and save it into /data directory."""
    upload_dir = "data"
    os.makedirs(upload_dir, exist_ok=True)
    file_path = os.path.join(upload_dir, file.filename)

    # Save uploaded file
    with open(file_path, "wb") as f:
        f.write(await file.read())

    # Optional: quickly test if readable
    if file.filename.endswith(".pdf"):
        data = load_pdf(file_path)
    elif file.filename.endswith(".docx"):
        data = load_docx(file_path)
    elif file.filename.endswith(".pptx"):
        data = load_pptx(file_path)
    elif file.filename.endswith(".xlsx"):
        data = load_xlsx(file_path)
    else:
        data = load_image(file_path)

    return {
        "message": "File uploaded successfully",
        "filename": file.filename,
        "pages_detected": len(data)
    }
