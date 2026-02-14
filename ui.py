import streamlit as st
from pypdf import PdfReader
import docx
from pptx import Presentation
import io


# ---------- PAGE CONFIG ----------
st.set_page_config(
    page_title="AI Document Extractor",
    page_icon="🧠",
    layout="centered",
)


# ---------- CUSTOM CSS ----------
st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(135deg, #18122B 0%, #443C68 50%, #393053 100%);
        color: #F5F5F5;
        font-family: "Segoe UI", system-ui, -apple-system, BlinkMacSystemFont, sans-serif;
    }
    .main-card {
        background: rgba(15, 15, 35, 0.85);
        border-radius: 18px;
        padding: 24px 28px;
        box-shadow: 0 18px 45px rgba(0, 0, 0, 0.55);
        border: 1px solid rgba(255, 255, 255, 0.08);
        backdrop-filter: blur(10px);
    }
    .app-title {
        font-size: 2.1rem;
        font-weight: 700;
        letter-spacing: 0.03em;
        text-align: center;
        margin-bottom: 0.25rem;
        color: #EDE4FF;
    }
    .app-subtitle {
        text-align: center;
        font-size: 0.95rem;
        color: #C0C5FF;
        margin-bottom: 1.5rem;
    }
    .upload-hint {
        font-size: 0.85rem;
        color: #B0B0D5;
        margin-top: 0.35rem;
    }
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #FF6A88 0%, #FFB86C 100%);
        color: #1B112F;
        border: none;
        border-radius: 999px;
        padding: 0.5rem 1.7rem;
        font-weight: 600;
        letter-spacing: 0.03em;
        box-shadow: 0 10px 25px rgba(0, 0, 0, 0.45);
        transition: all 0.18s ease-out;
    }
    .stButton > button[kind="primary"]:hover {
        transform: translateY(-1px) scale(1.01);
        box-shadow: 0 16px 40px rgba(0, 0, 0, 0.65);
        filter: brightness(1.03);
    }
    .stButton > button[kind="primary"]:active {
        transform: translateY(0px) scale(0.99);
        box-shadow: 0 8px 18px rgba(0, 0, 0, 0.55);
    }
    .stTextArea textarea {
        background-color: rgba(9, 9, 25, 0.9);
        border-radius: 12px;
        border: 1px solid rgba(255, 255, 255, 0.08);
        color: #EDE4FF;
        font-size: 0.86rem;
    }
    .section-header {
        font-size: 1rem;
        font-weight: 600;
        margin-top: 1.2rem;
        margin-bottom: 0.4rem;
        color: #F5EFFF;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------- HELPER FUNCTIONS ----------
def extract_text_from_pdf_bytes(file_bytes: bytes, max_pages: int = 5) -> str:
    reader = PdfReader(io.BytesIO(file_bytes))
    pages_text = []
    for i, page in enumerate(reader.pages):
        if i >= max_pages:
            break
        text = page.extract_text() or ""
        pages_text.append(text)
    return "\n".join(pages_text)


def extract_text_from_docx_bytes(file_bytes: bytes) -> str:
    doc = docx.Document(io.BytesIO(file_bytes))
    return "\n".join(p.text for p in doc.paragraphs)


def extract_text_from_pptx_bytes(file_bytes: bytes) -> str:
    prs = Presentation(io.BytesIO(file_bytes))
    texts = []
    for slide in prs.slides:
        for shape in slide.shapes:
            if hasattr(shape, "text"):
                texts.append(shape.text)
    return "\n".join(texts)


def extract_text_from_txt_bytes(file_bytes: bytes) -> str:
    return file_bytes.decode("utf-8", errors="ignore")


def extract_text(file) -> str:
    name = file.name
    ext = name.split(".")[-1].lower()
    content = file.read()

    if ext == "pdf":
        return extract_text_from_pdf_bytes(content)
    elif ext == "docx":
        return extract_text_from_docx_bytes(content)
    elif ext == "pptx":
        return extract_text_from_pptx_bytes(content)
    elif ext == "txt":
        return extract_text_from_txt_bytes(content)
    else:
        raise ValueError(f"Unsupported file type: .{ext}")


# ---------- LAYOUT ----------
st.markdown(
    """
    <div class="main-card">
        <div class="app-title">🧠 AI Document Extractor</div>
        <div class="app-subtitle">
            Upload any PDF, DOCX, PPTX or TXT and get clean text + a quick structured preview.
        </div>
    """,
    unsafe_allow_html=True,
)

col_left, col_right = st.columns([1.1, 0.9])

with col_left:
    uploaded_file = st.file_uploader(
        "Upload a document",
        type=["pdf", "docx", "pptx", "txt"],
        help="Supported: PDF, DOCX, PPTX, TXT with selectable text.",
    )
    st.markdown(
        '<div class="upload-hint">Tip: Use non-scanned files (with selectable text) for best results.</div>',
        unsafe_allow_html=True,
    )

    doc_type = st.selectbox(
        "Document type",
        ["generic", "invoice", "resume", "report"],
        help="Purely for labeling the output preview.",
    )

    extract_clicked = st.button("Extract ✨", type="primary")

with col_right:
    st.markdown(
        """
        <div style="font-size:0.9rem; color:#D7D7FF; padding-top:0.35rem;">
        <b>What this tool does:</b><br>
        • Reads text from common document formats<br>
        • Shows the raw extracted text<br>
        • Builds a simple structured preview (type + first 500 chars)<br><br>
        <span style="font-size:0.8rem; color:#A8A8D8;">
        This demo does not use a separate backend and runs fully on Streamlit Cloud.
        </span>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown("</div>", unsafe_allow_html=True)  # close main-card
st.markdown("---")


# ---------- EXTRACTION LOGIC ----------
if uploaded_file is not None and extract_clicked:
    with st.spinner("Extracting from your document... 🔍"):
        try:
            raw_text = extract_text(uploaded_file)
        except ValueError as e:
            st.error(str(e))
        except Exception as e:
            st.error(f"Failed to read document: {e}")
        else:
            if not raw_text.strip():
                st.error(
                    "Could not extract text. Try exporting as a fresh PDF/DOCX with selectable text (not scanned)."
                )
            else:
                st.markdown('<div class="section-header">📄 Raw text</div>', unsafe_allow_html=True)
                st.text_area(
                    "Text preview",
                    raw_text[:6000],
                    height=220,
                    label_visibility="collapsed",
                )

                # Simple structured preview
                st.markdown('<div class="section-header">🧩 Structured preview</div>', unsafe_allow_html=True)
                st.json(
                    {
                        "document_type": doc_type,
                        "filename": uploaded_file.name,
                        "text_length": len(raw_text),
                        "preview": raw_text[:500],
                    }
                )
elif uploaded_file is None:
    st.info("Upload a document first, then click Extract ✨.")
