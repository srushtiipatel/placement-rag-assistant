"""
Embeddings Module

This module provides a reusable function to obtain the sentence-transformer
embedding model using HuggingFaceEmbeddings from LangChain.
"""

from langchain_community.embeddings import HuggingFaceEmbeddings
from typing import Optional


_EMBEDDINGS_MODEL = None


def get_embeddings(model_name: str = "all-MiniLM-L6-v2") -> HuggingFaceEmbeddings:
    """
    Get or create the HuggingFace embedding model instance.

    The model is cached after the first call to avoid reloading.

    Args:
        model_name: Name of the sentence-transformers model to use.
                    Defaults to "all-MiniLM-L6-v2".

    Returns:
        HuggingFaceEmbeddings: Configured embedding model instance.
    """
    global _EMBEDDINGS_MODEL

    if _EMBEDDINGS_MODEL is None:
        _EMBEDDINGS_MODEL = HuggingFaceEmbeddings(
            model_name=model_name,
            model_kwargs={"device": "cpu"},   # Use CPU for compatibility
            encode_kwargs={"normalize_embeddings": True}
        )

    return _EMBEDDINGS_MODEL