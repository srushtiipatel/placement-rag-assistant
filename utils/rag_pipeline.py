"""
RAG Pipeline Module - Using Official Google Gemini API
"""

import os
from typing import Dict, Any, List, Optional
from dotenv import load_dotenv
import google.generativeai as genai
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from utils.prompts import get_rag_prompt


def setup_rag(
    vector_store: Optional[FAISS] = None,
    persist_path: str = "vector_store"
):
    """
    Set up the RAG components (retriever).
    """
    load_dotenv()

    # Get Gemini API key
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("GEMINI_API_KEY not set in environment or .env file.")
        return None

    # Configure Gemini
    genai.configure(api_key=api_key)

    # Load vector store if not provided
    if vector_store is None:
        from utils.vector_store import load_vector_store
        vector_store = load_vector_store(persist_path)
        if vector_store is None:
            print("Failed to load vector store.")
            return None

    # Create retriever (top 4 chunks)
    retriever = vector_store.as_retriever(search_kwargs={"k": 4})

    return retriever


def answer_question(
    question: str,
    retriever=None,
    vector_store: Optional[FAISS] = None,
    persist_path: str = "vector_store"
) -> Dict[str, Any]:
    """
    Answer a question using Gemini API.
    """
    response = {
        "answer": "",
        "sources": [],
        "error": None
    }

    try:
        # Get retriever
        if retriever is None:
            retriever = setup_rag(vector_store, persist_path)
            if retriever is None:
                response["error"] = "RAG pipeline setup failed. Check API key or vector store."
                return response

        # Retrieve relevant documents
        docs = retriever.invoke(question)

        if not docs:
            response["answer"] = "I couldn't find relevant information in the uploaded documents."
            return response

        # Prepare context
        context = "\n\n".join([doc.page_content for doc in docs])

        # Get prompt
        prompt_template = get_rag_prompt()
        prompt = prompt_template.format(context=context, question=question)

        # ✅ CORRECT MODEL NAME
        model = genai.GenerativeModel('gemini-2.5-flash')
        
        # Generate response
        result = model.generate_content(prompt)
        response["answer"] = result.text

        # Extract sources ONLY if the answer is not the default "not found" message
        if "couldn't find this information" not in response["answer"].lower():
            seen = set()
            for doc in docs:
                metadata = doc.metadata
                filename = metadata.get("filename", "unknown")
                page = metadata.get("page", "N/A")
                key = (filename, page)
                if key not in seen:
                    seen.add(key)
                    response["sources"].append({
                        "filename": filename,
                        "page": page
                    })

    except Exception as e:
        response["error"] = f"Error: {str(e)}"

    return response