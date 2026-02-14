from pypdf import PdfReader
import os
from typing import Optional
from .models import GenericExtraction


def extract_text_from_pdf(path: str, max_pages: int = 5) -> str:
    reader = PdfReader(path)
    pages_text = []
    for i, page in enumerate(reader.pages):
        if i >= max_pages:
            break
        text = page.extract_text() or ""
        pages_text.append(text)
    return "\n".join(pages_text)


def extract_text_from_docx(path: str) -> str:
    import docx
    doc = docx.Document(path)
    return "\n".join(p.text for p in doc.paragraphs)


def extract_text_from_pptx(path: str) -> str:
    from pptx import Presentation
    prs = Presentation(path)
    texts = []
    for slide in prs.slides:
        for shape in slide.shapes:
            if hasattr(shape, "text"):
                texts.append(shape.text)
    return "\n".join(texts)


def extract_text_from_txt(path: str) -> str:
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()


def extract_text_from_file(path: str, filename: Optional[str] = None) -> str:
    name = filename or os.path.basename(path)
    ext = os.path.splitext(name)[1].lower()

    if ext == ".pdf":
        text = extract_text_from_pdf(path)
    elif ext == ".docx":
        text = extract_text_from_docx(path)
    elif ext == ".pptx":
        text = extract_text_from_pptx(path)
    elif ext == ".txt":
        text = extract_text_from_txt(path)
    else:
        raise ValueError(f"Unsupported file type: {ext}")

    return text


def extract_structured_with_ai(raw_text: str, doc_type: str = "generic") -> GenericExtraction:
    # still a dummy for now
    preview = raw_text[:500]
    return GenericExtraction(fields={"document_type": doc_type, "preview": preview})
