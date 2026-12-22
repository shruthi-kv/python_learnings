from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.schemas.document import DocumentInfo, UploadResponse
from app.services.rag import index_text, list_documents

router = APIRouter(prefix="/documents", tags=["documents"])
MAX_UPLOAD_BYTES = 2 * 1024 * 1024


# Validate and index one uploaded text or Markdown file.
@router.post("", response_model=UploadResponse, status_code=201)
def upload_document(file: UploadFile = File(...)):
    filename = Path(file.filename or "").name
    if not filename.lower().endswith((".txt", ".md")):
        raise HTTPException(status_code=400, detail="Upload a .txt or .md file.")

    content = file.file.read(MAX_UPLOAD_BYTES + 1)
    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="Files must be 2 MB or smaller.")

    # Decode the upload as UTF-8 before passing it to the RAG service.
    try:
        text = content.decode("utf-8").strip()
    except UnicodeDecodeError as error:
        raise HTTPException(
            status_code=400,
            detail="The file must contain UTF-8 text.",
        ) from error

    if not text:
        raise HTTPException(status_code=400, detail="The file is empty.")

    # Index the document and return how many chunks were created.
    chunk_count = index_text(filename, text)
    return UploadResponse(filename=filename, chunks=chunk_count)


# Return indexed filenames and the number of chunks for each.
@router.get("", response_model=list[DocumentInfo])
def get_documents():
    return list_documents()
