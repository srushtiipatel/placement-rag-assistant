"""
Vector Store Module

This module provides functions to build and load a FAISS vector database.
It uses embeddings from the embeddings module to index LangChain Documents.
"""

import os
from typing import Optional, List
from langchain_core.documents import Document
from langchain_community.vectorstores import FAISS
from utils.embeddings import get_embeddings


DEFAULT_PERSIST_PATH = "vector_store"


def build_vector_store(
    documents: List[Document],
    persist_path: str = DEFAULT_PERSIST_PATH
) -> Optional[FAISS]:
    """
    Build a FAISS vector store from documents and save it locally.

    Args:
        documents: List of LangChain Document objects to index.
        persist_path: Directory path to save the vector store.

    Returns:
        FAISS vector store instance, or None if documents are empty.
    """
    if not documents:
        print("No documents provided to build vector store.")
        return None

    # Get the embedding model
    embeddings = get_embeddings()

    # Create FAISS index from documents
    vector_store = FAISS.from_documents(documents, embeddings)

    # Ensure the persist directory exists
    os.makedirs(persist_path, exist_ok=True)

    # Save the index locally
    vector_store.save_local(persist_path)

    return vector_store


def load_vector_store(
    persist_path: str = DEFAULT_PERSIST_PATH
) -> Optional[FAISS]:
    """
    Load a previously saved FAISS vector store from disk.

    Args:
        persist_path: Directory path where the vector store is saved.

    Returns:
        FAISS vector store instance, or None if not found or corrupted.
    """
    # Check if the index files exist
    index_file = os.path.join(persist_path, "index.faiss")
    pkl_file = os.path.join(persist_path, "index.pkl")

    if not (os.path.exists(index_file) and os.path.exists(pkl_file)):
        print(f"Vector store not found at '{persist_path}'.")
        return None

    try:
        # Get the embedding model
        embeddings = get_embeddings()

        # Load the vector store
        vector_store = FAISS.load_local(
            persist_path,
            embeddings,
            allow_dangerous_deserialization=True
        )
        return vector_store
    except Exception as e:
        print(f"Error loading vector store: {e}")
        return None