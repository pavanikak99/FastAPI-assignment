# app/routers/documents.py
import os
from fastapi import APIRouter, UploadFile, File, HTTPException
from app.utils.db import get_db_connection
from app.utils.text_processing import extract_text_from_pdf
from app.services.vector_store import index_document
from fastapi import Path

router = APIRouter()
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# POST endpoint to upload document
@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported for now")

    # save file
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as f:
        f.write(await file.read())

    # extract text
    content = extract_text_from_pdf(file_path)

    # store metadata + content in DB
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO documents (filename, filepath, content)
        VALUES (%s, %s, %s) RETURNING id;
        """,
        (file.filename, file_path, content)
    )
    doc_id = cur.fetchone()["id"]
    conn.commit()
    cur.close()
    conn.close()

    return {"document_id": doc_id, "filename": file.filename, "chars": len(content)}

# GET endpoint to test router
@router.get("/test")
async def test_documents():
    return {"message": "Documents router is working!"}

@router.post("/index/{doc_id}")
def index_doc(doc_id: int = Path(..., ge=1)):
    # load the document content from DB
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT content FROM documents WHERE id = %s;", (doc_id,))
    row = cur.fetchone()
    cur.close()
    conn.close()

    if not row or not row["content"]:
        raise HTTPException(status_code=404, detail="Document not found or has no content")

    result = index_document(doc_id, row["content"])
    return {"document_id": doc_id, **result}
