# routes/delete.py   (rename if you want, or keep as delete_routes.py)
from fastapi import APIRouter, HTTPException
import os
from modules.vector_utils import index
from modules.utils import load_metadata, save_metadata

router = APIRouter()

DATA_DIR = "data"   # relative to project root

@router.delete("/delete/{filename}")
async def delete_file(filename: str):
    """
    DELETE /delete/report.pdf  → deletes file + Pinecone vectors + metadata
    """
    file_path = os.path.join(DATA_DIR, filename)

    # 1. Check local file
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail=f"File '{filename}' not found in data/")

    try:
        # 2. Delete from Pinecone
        print(f"[Pinecone] Deleting vectors with source='{filename}'")
        index.delete(filter={"source": filename})

        # 3. Delete local file
        os.remove(file_path)
        print(f"[Local] Deleted: {file_path}")

        # 4. Update metadata.json
        metadata = load_metadata()
        if filename in metadata:
            del metadata[filename]
            save_metadata(metadata)
            print(f"[Metadata] Removed entry for {filename}")

        return {
            "message": f"File '{filename}' and its embeddings deleted successfully.",
            "file_deleted": True,
            "pinecone_vectors_deleted": True
        }

    except Exception as e:
        print(f"[ERROR] {e}")
        raise HTTPException(status_code=500, detail=f"Error deleting file: {str(e)}")