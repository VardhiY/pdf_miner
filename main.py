import os
import uuid

from fastapi import FastAPI, UploadFile, File, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from .models import ExtractResponse
from .extractor import extract_text_from_file, extract_structured_with_ai

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

app = FastAPI(
    title="AI Document Extractor (Any Doc)",
    version="0.3.0",
)

# Allow Streamlit frontend to talk to this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {"status": "ok", "message": "AI Document Extractor API"}


@app.post("/extract", response_model=ExtractResponse)
async def extract(
    file: UploadFile = File(...),
    doc_type: str = Query(
        "generic",
        description="Type of document: generic, invoice, resume, report, etc.",
    ),
):
    # 1) Save uploaded file
    file_id = str(uuid.uuid4())
    ext = os.path.splitext(file.filename)[1]
    save_path = os.path.join(UPLOAD_DIR, f"{file_id}{ext}")

    with open(save_path, "wb") as f:
        content = await file.read()
        f.write(content)

    # 2) Simple size limit so it doesn't hang on huge files
    file_size_mb = os.path.getsize(save_path) / (1024 * 1024)
    if file_size_mb > 5:
        raise HTTPException(
            status_code=400,
            detail="File too large for demo (max 5MB). Try a smaller document.",
        )

    # 3) Extract raw text (fast, limited pages for PDFs)
    try:
        raw_text = extract_text_from_file(save_path, filename=file.filename)
    except ValueError as e:
        # unsupported file type
        raise HTTPException(status_code=400, detail=str(e))

    if not raw_text.strip():
        raise HTTPException(
            status_code=400,
            detail=(
                "Could not extract text from this document. "
                "Try exporting your resume as a fresh PDF or DOCX with selectable text "
                "(not a scanned image)."
            ),
        )

    # 4) AI-based structured extraction (currently simple preview/dummy)
    structured = extract_structured_with_ai(raw_text, doc_type=doc_type)

    return ExtractResponse(
        filename=file.filename,
        content_type=file.content_type or "",
        raw_text=raw_text,
        extracted=structured,
    )
