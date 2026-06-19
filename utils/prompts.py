"""
Prompts Module

This module defines the prompt template for the Gemini model.
It enforces that answers are based solely on the retrieved context.
"""

from langchain_core.prompts import PromptTemplate

def get_rag_prompt() -> PromptTemplate:
    """
    Returns the prompt template for RAG-based question answering.

    The template instructs the model to:
    - Answer only using the provided context.
    - Cite source filenames when possible.
    - Respond with a concise and accurate answer.
    - State "I couldn't find this information in the uploaded documents."
      if the context does not contain the answer.

    Returns:
        PromptTemplate: LangChain prompt template.
    """
    template = """You are a helpful assistant for placement preparation.

Use the following pieces of context to answer the user's question.
If the context does not contain the answer, say "I couldn't find this information in the uploaded documents."
Do not use any external knowledge or prior training data.

Context:
{context}

Question: {question}

Instructions:
- Answer ONLY based on the provided context.
- If the context contains the answer, give a confident, clear, and concise response.
- If the context does NOT contain the answer, respond exactly:
  "I couldn't find this information in the uploaded documents."
- When referencing information, mention the source filename (e.g., "According to amazon_interview.pdf...").
- Be specific and direct. Do not say "I couldn't find" if you found the information.

Answer:"""

    return PromptTemplate(template=template, input_variables=["context", "question"])