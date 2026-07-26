"""
extractor.py
------------
Module responsible for extracting raw text from various resume document formats
including PDF (.pdf), Word Documents (.docx), and Plain Text (.txt).

Uses:
- PyMuPDF (fitz) for PDF documents
- python-docx for DOCX files
"""

import io
import fitz  # PyMuPDF
import docx


def extract_text_from_pdf(file_source) -> str:
    """
    Extract raw text from a PDF file stream or file path.
    
    :param file_source: File path (str), bytes, or Streamlit UploadedFile stream.
    :return: Extracted text string.
    """
    if hasattr(file_source, "seek"):
        file_source.seek(0)

    text = ""
    if isinstance(file_source, (str, bytes)):
        if isinstance(file_source, str):
            doc = fitz.open(file_source)
        else:
            doc = fitz.open(stream=file_source, filetype="pdf")
    else:
        # Streamlit UploadedFile stream
        stream_bytes = file_source.read()
        doc = fitz.open(stream=stream_bytes, filetype="pdf")

    for page in doc:
        page_text = page.get_text("text")
        if page_text:
            text += page_text + "\n"
    
    doc.close()
    return text.strip()


def extract_text_from_docx(file_source) -> str:
    """
    Extract raw text from a DOCX document (paragraphs and tables).
    
    :param file_source: File path (str), bytes, or Streamlit UploadedFile stream.
    :return: Extracted text string.
    """
    if hasattr(file_source, "seek"):
        file_source.seek(0)

    if isinstance(file_source, bytes):
        doc = docx.Document(io.BytesIO(file_source))
    elif hasattr(file_source, "read"):
        stream_bytes = file_source.read()
        doc = docx.Document(io.BytesIO(stream_bytes))
    else:
        doc = docx.Document(file_source)

    text_parts = []
    # 1. Extract paragraph text
    for paragraph in doc.paragraphs:
        if paragraph.text.strip():
            text_parts.append(paragraph.text.strip())
            
    # 2. Extract embedded table text
    for table in doc.tables:
        for row in table.rows:
            row_text = [cell.text.strip() for cell in row.cells if cell.text.strip()]
            if row_text:
                text_parts.append(" | ".join(row_text))

    return "\n".join(text_parts).strip()


def extract_text_from_txt(file_source) -> str:
    """
    Extract text from a TXT file.
    
    :param file_source: File path (str), bytes, or Streamlit UploadedFile stream.
    :return: Extracted text string.
    """
    if hasattr(file_source, "seek"):
        file_source.seek(0)

    if isinstance(file_source, str):
        with open(file_source, "r", encoding="utf-8", errors="ignore") as f:
            return f.read().strip()
    elif hasattr(file_source, "read"):
        content = file_source.read()
        if isinstance(content, bytes):
            return content.decode("utf-8", errors="ignore").strip()
        return str(content).strip()
    elif isinstance(file_source, bytes):
        return file_source.decode("utf-8", errors="ignore").strip()
    return ""


def extract_raw_text(file_obj, filename: str) -> tuple[str, str | None]:
    """
    Dispatcher function to extract text based on filename extension.
    
    :param file_obj: Streamlit UploadedFile or file path / bytes.
    :param filename: Original filename to determine type (.pdf, .docx, .txt).
    :return: Tuple (extracted_text, error_message).
    """
    if not filename:
        return "", "Invalid file name provided."
        
    ext = filename.lower().split(".")[-1]
    
    try:
        if ext == "pdf":
            text = extract_text_from_pdf(file_obj)
        elif ext == "docx":
            text = extract_text_from_docx(file_obj)
        elif ext == "txt":
            text = extract_text_from_txt(file_obj)
        else:
            return "", f"Unsupported file extension '.{ext}'. Please upload a PDF, DOCX, or TXT file."
            
        if not text or not text.strip():
            return "", "The file appears to be empty or contains unreadable text (e.g. scanned image without OCR)."
            
        return text, None
        
    except Exception as e:
        return "", f"Failed to extract text from '{filename}': {str(e)}"
