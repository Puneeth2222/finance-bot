import io
import pandas as pd


def parse_uploaded_file(uploaded_file) -> str:
    """
    Parse an uploaded Streamlit file object and return its content as a string.
    Supports: CSV, XLSX, TXT, PDF, DOCX
    """
    name = uploaded_file.name.lower()

    # Seek to start in case the stream was already read
    if hasattr(uploaded_file, "seek"):
        uploaded_file.seek(0)

    raw = uploaded_file.read()

    if not raw:
        raise ValueError("File appears to be empty or could not be read.")

    if name.endswith(".csv"):
        return _parse_csv(raw)
    elif name.endswith(".xlsx") or name.endswith(".xls"):
        return _parse_excel(raw)
    elif name.endswith(".txt"):
        return _parse_text(raw)
    elif name.endswith(".pdf"):
        return _parse_pdf(raw)
    elif name.endswith(".docx"):
        return _parse_docx(raw)
    else:
        raise ValueError(f"Unsupported file type: {uploaded_file.name}")


def _parse_csv(raw: bytes) -> str:
    df = pd.read_csv(io.BytesIO(raw))
    summary = f"CSV file with {len(df)} rows and {len(df.columns)} columns.\n"
    summary += f"Columns: {', '.join(df.columns.tolist())}\n\n"
    summary += df.to_string(index=False, max_rows=50)
    return summary


def _parse_excel(raw: bytes) -> str:
    df = pd.read_excel(io.BytesIO(raw))
    summary = f"Excel file with {len(df)} rows and {len(df.columns)} columns.\n"
    summary += f"Columns: {', '.join(df.columns.tolist())}\n\n"
    summary += df.to_string(index=False, max_rows=50)
    return summary


def _parse_text(raw: bytes) -> str:
    return raw.decode("utf-8", errors="ignore")


def _parse_pdf(raw: bytes) -> str:
    try:
        import pypdf
        reader = pypdf.PdfReader(io.BytesIO(raw))
        pages = [page.extract_text() or "" for page in reader.pages]
        text = "\n\n".join(pages).strip()
        return text if text else "PDF appears to be empty or image-based (no extractable text)."
    except ImportError:
        raise ValueError("PDF parsing requires pypdf. Run: pip install pypdf")


def _parse_docx(raw: bytes) -> str:
    try:
        from docx import Document
        doc = Document(io.BytesIO(raw))
        return "\n".join(p.text for p in doc.paragraphs if p.text.strip())
    except ImportError:
        raise ValueError("DOCX parsing requires python-docx. Run: pip install python-docx")
