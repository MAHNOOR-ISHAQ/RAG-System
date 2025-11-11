# routes/list_files.py
from fastapi import APIRouter
import os

router = APIRouter()

DATA_FOLDER = "data"  

@router.get("/list_files")
def list_files():
    try:
        files = os.listdir(DATA_FOLDER)  
        files = [f for f in files if os.path.isfile(os.path.join(DATA_FOLDER, f))]  
        return {"files": files, "count": len(files)}
    except Exception as e:
        return {"error": str(e)}
