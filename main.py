
from fastapi import FastAPI
def safe_import(name):
    try:
        module = __import__(name, fromlist=["router"])
        router = module.router
        print(f"{name} imported → {router}")
        return router
    except Exception as e:
        print(f"IMPORT FAILED: {name} → {e}")
        return None

upload_router      = safe_import("routes.upload_routes")
embed_router       = safe_import("routes.embed_routes")
query_router       = safe_import("routes.query_routes")
chat_router        = safe_import("routes.chat_routes")
delete_router      = safe_import("routes.delete_routes")
list_files_router  = safe_import("routes.list_files_routes")


app = FastAPI(
    title="RAG System API",
    description="Retrieval-Augmented Generation system for document understanding",
    version="1.0.0"
)


if upload_router:
    app.include_router(upload_router, prefix="/upload", tags=["Upload"])
else:
    print("upload_router is MISSING! /upload endpoint will 404")

if embed_router:
    app.include_router(embed_router, prefix="/embed", tags=["Embed"])

if query_router:
    app.include_router(query_router, prefix="/query", tags=["Query"])

if chat_router:
    app.include_router(chat_router, prefix="/chat", tags=["Chat"])

if delete_router:
    app.include_router(delete_router, prefix="/delete", tags=["Delete"])

if list_files_router:
    app.include_router(list_files_router, prefix="/list", tags=["List"])

@app.get("/")
def home():
    return {"message": "Welcome to the RAG System API!"} 