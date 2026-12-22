from fastapi import FastAPI
from app.routers.chat import router as chat_router
from app.routers.documents import router as documents_router

app = FastAPI(title="Study Notes Q&A")

# Provide a quick endpoint to check whether the API is running.
@app.get("/api/health")
def health():
    return {"status": "ok"}

# Add the document and chat routes under the /api prefix.
app.include_router(documents_router, prefix="/api")
app.include_router(chat_router, prefix="/api")