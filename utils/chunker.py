"""
Chunker Module

This module splits extracted text into overlapping chunks using LangChain's
RecursiveCharacterTextSplitter. It preserves metadata (filename, page number)
for each chunk.
"""

from typing import List, Dict, Any
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

def chunk_documents(
    extracted_pages: List[Dict[str, Any]],
    chunk_size: int = 1000,
    chunk_overlap: int = 200
) -> List[Document]:
    """
    Split page texts into overlapping chunks and return LangChain Documents.

    Args:
        extracted_pages: List of dicts from pdf_loader.py, each containing
                         "text", "page", "filename".
        chunk_size: Maximum number of characters per chunk.
        chunk_overlap: Number of overlapping characters between chunks.

    Returns:
        List of LangChain Document objects with page_content and metadata
        containing "filename" and "page".
    """
    # Initialize the text splitter
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", " ", ""],
        length_function=len,
    )

    documents = []

    for page_data in extracted_pages:
        text = page_data.get("text", "")
        filename = page_data.get("filename", "unknown.pdf")
        page = page_data.get("page", 0)

        # Split the text into chunks
        chunks = text_splitter.split_text(text)

        # Create a Document for each chunk
        for chunk_text in chunks:
            doc = Document(
                page_content=chunk_text,
                metadata={
                    "filename": filename,
                    "page": page
                }
            )
            documents.append(doc)

    return documents