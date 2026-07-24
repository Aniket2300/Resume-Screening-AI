import os
import docx2txt
import pdfplumber
 
 
def extract_text(filepath):
    ext = os.path.splitext(filepath)[1].lower()
 
    if ext == ".pdf":
        return _extract_pdf(filepath)
    elif ext == ".docx":
        return _extract_docx(filepath)
    elif ext == ".txt":
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()
    else:
        raise ValueError(f"Unsupported file type: {ext}")
 
 
def _extract_pdf(filepath):
    text_chunks = []
    with pdfplumber.open(filepath) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text_chunks.append(page_text)
    return "\n".join(text_chunks)
 
 
def _extract_docx(filepath):
    return docx2txt.process(filepath) or ""