"""
Placement Prep RAG Assistant - Streamlit App
"""

import streamlit as st
import os
from typing import List
from datetime import datetime
from utils.pdf_loader import load_pdfs
from utils.chunker import chunk_documents
from utils.vector_store import build_vector_store, load_vector_store
from utils.rag_pipeline import setup_rag, answer_question
from utils.chat_db import save_chat, get_all_chats, delete_chat, delete_all_chats, rename_chat


# ------------------------- Page Configuration -------------------------
st.set_page_config(
    page_title="Placement Prep RAG Assistant",
    page_icon="📚",
    layout="wide"
)

# ------------------------- Session State Initialization -------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []
if "vector_store" not in st.session_state:
    st.session_state.vector_store = None
if "rag_components" not in st.session_state:
    st.session_state.rag_components = None
if "processed" not in st.session_state:
    st.session_state.processed = False
if "current_session_id" not in st.session_state:
    st.session_state.current_session_id = None
if "show_old_chat" not in st.session_state:
    st.session_state.show_old_chat = False
if "selected_chat_id" not in st.session_state:
    st.session_state.selected_chat_id = None


# ------------------------- Sidebar -------------------------
with st.sidebar:
    st.header("📄 Upload Documents")
    
    # File uploader
    uploaded_files = st.file_uploader(
        "Choose PDF files",
        type=["pdf"],
        accept_multiple_files=True
    )
    
    # Process button
    if st.button("Process Documents", type="primary", use_container_width=True):
        if uploaded_files:
            with st.spinner("Processing documents..."):
                try:
                    with st.status("Loading PDFs...", expanded=True) as status:
                        extracted_pages = load_pdfs(uploaded_files)
                        if not extracted_pages:
                            st.error("No text extracted from uploaded PDFs.")
                            st.stop()
                        st.write(f"Extracted {len(extracted_pages)} pages.")
                    
                    with st.status("Chunking text...", expanded=True) as status:
                        documents = chunk_documents(extracted_pages)
                        if not documents:
                            st.error("No chunks created from the extracted text.")
                            st.stop()
                        st.write(f"Created {len(documents)} chunks.")
                    
                    with st.status("Building vector store...", expanded=True) as status:
                        vector_store = build_vector_store(documents, persist_path="vector_store")
                        if vector_store is None:
                            st.error("Failed to build vector store.")
                            st.stop()
                        st.session_state.vector_store = vector_store
                        st.write("Vector store created and saved.")
                    
                    with st.status("Setting up RAG pipeline...", expanded=True) as status:
                        retriever = setup_rag(vector_store=vector_store, persist_path="vector_store")
                        if retriever is None:
                            st.error("Failed to set up RAG pipeline. Check your API key.")
                            st.stop()
                        st.session_state.rag_components = retriever
                        st.write("RAG pipeline ready.")
                    
                    st.session_state.processed = True
                    st.success("Documents processed successfully! You can now ask questions.")
                except Exception as e:
                    st.error(f"Error during processing: {e}")
        else:
            st.warning("Please upload at least one PDF file.")
    
    # Display processing status
    if st.session_state.processed:
        st.success("✅ Ready")
    else:
        st.info("Upload PDFs and click 'Process Documents'")
    
    st.divider()
    
    # ------------------------- Chat History Management (IN SIDEBAR) -------------------------
    st.subheader("💬 Chat History")
    
    # Button to view old chats
    if st.button("📂 View Saved Chats", use_container_width=True):
        st.session_state.show_old_chat = not st.session_state.show_old_chat
    
    # Show saved chats
    if st.session_state.show_old_chat:
        saved_chats = get_all_chats()
        
        if not saved_chats:
            st.info("No saved chats found.")
        else:
            for chat in saved_chats:
                # Format timestamp
                try:
                    dt = datetime.fromisoformat(chat["timestamp"])
                    timestamp = dt.strftime("%Y-%m-%d %H:%M")
                except:
                    timestamp = chat["timestamp"][:16]
                
                # Get chat name or use default
                chat_name = chat.get("name")
                if not chat_name:
                    # Generate name from first user message
                    first_user_msg = next((msg["content"][:30] for msg in chat["messages"] if msg["role"] == "user"), "Untitled")
                    chat_name = f"{first_user_msg}..."
                
                msg_count = len(chat["messages"])
                
                # Display with rename option
                with st.container():
                    col1, col2, col3 = st.columns([3, 1, 1])
                    
                    with col1:
                        if st.button(f"📝 {chat_name}", key=f"chat_{chat['id']}", use_container_width=True):
                            st.session_state.selected_chat_id = chat["id"]
                            st.session_state.messages = chat["messages"]
                            st.rerun()
                        st.caption(f"📅 {timestamp} • {msg_count} messages")
                    
                    with col2:
                        # Rename button
                        if st.button("✏️", key=f"rename_{chat['id']}"):
                            st.session_state[f"renaming_{chat['id']}"] = True
                            st.rerun()
                    
                    with col3:
                        if st.button("🗑️", key=f"delete_{chat['id']}"):
                            delete_chat(chat["id"])
                            st.rerun()
                    
                    # Show rename input if renaming
                    if st.session_state.get(f"renaming_{chat['id']}", False):
                        new_name = st.text_input("New name:", value=chat_name, key=f"new_name_{chat['id']}")
                        col1, col2 = st.columns(2)
                        with col1:
                            if st.button("✅ Save", key=f"save_rename_{chat['id']}"):
                                if new_name.strip():
                                    rename_chat(chat["id"], new_name.strip())
                                    st.session_state[f"renaming_{chat['id']}"] = False
                                    st.rerun()
                        with col2:
                            if st.button("❌ Cancel", key=f"cancel_rename_{chat['id']}"):
                                st.session_state[f"renaming_{chat['id']}"] = False
                                st.rerun()
                    
                    st.divider()
            
            # Delete all button
            if st.button("🗑️ Delete All Chats", use_container_width=True, type="secondary"):
                delete_all_chats()
                st.rerun()
    
    # Save current chat button
    if st.session_state.messages:
        if st.button("💾 Save Current Chat", use_container_width=True):
            # Generate name from first user message
            first_msg = next((msg["content"][:30] for msg in st.session_state.messages if msg["role"] == "user"), "Untitled")
            session_id = save_chat(st.session_state.messages, first_msg)
            st.session_state.current_session_id = session_id
            st.success(f"Chat saved!")
    
    st.divider()
    st.caption("📌 Sources will be cited in answers.")


# ------------------------- Main Chat Interface -------------------------
st.title("📚 Placement Prep RAG Assistant")
st.caption("Ask questions about your uploaded placement documents.")

# Chat history display
chat_container = st.container()

with chat_container:
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg["role"] == "assistant" and "sources" in msg:
                sources = msg["sources"]
                if sources:
                    with st.expander("📖 Sources"):
                        for src in sources:
                            st.write(f"- {src.get('filename', 'unknown')} (page {src.get('page', 'N/A')})")

# Input for new question
if prompt := st.chat_input("Ask your question..."):
    # Add user message to history
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    with chat_container:
        with st.chat_message("user"):
            st.markdown(prompt)
    
    if st.session_state.processed and st.session_state.rag_components is not None:
        with st.spinner("Thinking..."):
            response = answer_question(
                question=prompt,
                retriever=st.session_state.rag_components,
                vector_store=st.session_state.vector_store,
                persist_path="vector_store"
            )
            
            if response.get("error"):
                answer = f"❌ {response['error']}"
                sources = []
            else:
                answer = response.get("answer", "I couldn't generate an answer.")
                sources = response.get("sources", [])
            
            st.session_state.messages.append({
                "role": "assistant",
                "content": answer,
                "sources": sources
            })
            
            with chat_container:
                with st.chat_message("assistant"):
                    st.markdown(answer)
                    if sources:
                        with st.expander("📖 Sources"):
                            for src in sources:
                                st.write(f"- {src.get('filename', 'unknown')} (page {src.get('page', 'N/A')})")
    else:
        error_msg = "Please process documents first using the sidebar."
        st.session_state.messages.append({"role": "assistant", "content": error_msg, "sources": []})
        with chat_container:
            with st.chat_message("assistant"):
                st.error(error_msg)