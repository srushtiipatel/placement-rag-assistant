"""
PDF Loader Module

This module extracts text from PDF files page by page using PyMuPDF.
It handles multiple files, preserves page numbers and filenames, and
returns a list of dictionaries for downstream processing.
"""

import fitz  # PyMuPDF
from typing import List, Dict, Any, Union
from pathlib import Path
import io


def load_pdfs(
    pdf_sources: List[Union[str, Path, io.BytesIO]]
) -> List[Dict[str, Any]]:
    """
    Extract text from multiple PDFs page by page.

    Args:
        pdf_sources: List of file paths (str or Path) or file-like objects
                     (e.g., BytesIO from Streamlit UploadedFile).

    Returns:
        List of dictionaries, each containing:
            - "text": extracted text from the page
            - "page": page number (1-indexed)
            - "filename": original filename (if available)
    """
    extracted_pages = []

    for source in pdf_sources:
        # Determine filename for metadata
        filename = _get_filename(source)

        try:
            # Open the PDF document
            doc = fitz.open(stream=source.read(), filetype="pdf") if hasattr(source, 'read') else fitz.open(source)

            if doc.page_count == 0:
                # Empty PDF – skip but log (we just continue)
                continue

            for page_num in range(doc.page_count):
                page = doc[page_num]
                text = page.get_text()

                # Append only if text is non-empty (or we can keep empty pages)
                # We'll keep all pages, even empty, to preserve structure.
                extracted_pages.append({
                    "text": text,
                    "page": page_num + 1,  # 1-indexed
                    "filename": filename
                })

            doc.close()

        except Exception as e:
            # Log or handle extraction error gracefully.
            # In production, you might want to log the error.
            # We'll skip this file and continue.
            print(f"Error processing PDF '{filename}': {e}")
            continue

    return extracted_pages


def _get_filename(source: Union[str, Path, io.BytesIO]) -> str:
    """
    Helper to extract a human-readable filename from a source.
    """
    if isinstance(source, (str, Path)):
        return Path(source).name
    elif hasattr(source, 'name'):
        # For UploadedFile objects, they have a .name attribute
        return source.name
    else:
        return "unknown.pdf"