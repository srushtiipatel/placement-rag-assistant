```markdown
# 📚 Placement Prep RAG Assistant

[![Python](https://img.shields.io/badge/Python-3.11-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.28+-red.svg)](https://streamlit.io/)
[![LangChain](https://img.shields.io/badge/LangChain-0.1+-green.svg)](https://langchain.com/)
[![Gemini](https://img.shields.io/badge/Gemini-API-yellow.svg)](https://ai.google.dev/)
[![License](https://img.shields.io/badge/License-MIT-lightgrey.svg)](LICENSE)

> An intelligent RAG (Retrieval-Augmented Generation) assistant for placement preparation. Upload your PDFs (interview experiences, DSA notes, company guides) and ask questions – get accurate answers with source citations.

---

## 📖 Overview

**Placement Prep RAG Assistant** helps students streamline their placement preparation by providing a chat interface over their uploaded study materials. It extracts text from PDFs, chunks and embeds the content, stores vectors in FAISS, and uses Google's Gemini model to answer questions based solely on the provided documents. Every answer includes references to the source filename and page number, ensuring transparency and trust.

---

## ✨ Features

- 📄 **Upload multiple PDFs** – Drag‑and‑drop or browse.
- 🔍 **Intelligent retrieval** – FAISS vector search for relevant chunks.
- 🤖 **Gemini‑powered answers** – Context‑aware, concise responses.
- 📌 **Source citations** – Shows filename and page number for each answer.
- 💬 **Chat history** – Maintains conversation during session.
- ⚡ **Modular codebase** – Clean, beginner‑friendly, well‑commented.
- 🖥️ **Streamlit UI** – Simple and interactive.

---

## 🧱 Architecture

```
User uploads PDF(s)
       ↓
PyMuPDF extracts text + page numbers
       ↓
RecursiveCharacterTextSplitter chunks text
       ↓
Sentence‑Transformers (all‑MiniLM‑L6‑v2) create embeddings
       ↓
FAISS stores vectors locally
       ↓
User asks a question
       ↓
FAISS retrieves top‑4 relevant chunks
       ↓
Retrieved chunks + prompt → Gemini API
       ↓
Answer + source citations displayed
```

---

## 🛠️ Tech Stack

| Component | Technology |
|-----------|------------|
| Frontend | Streamlit |
| Backend | Python 3.11 |
| LLM | Gemini API (free tier) |
| Framework | LangChain |
| PDF Processing | PyMuPDF |
| Embeddings | sentence-transformers / all-MiniLM-L6-v2 |
| Vector DB | FAISS (local) |
| Environment | python-dotenv |
| Deployment | Streamlit Community Cloud |
| Version Control | GitHub |

---

## 📦 Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/placement-rag-assistant.git
   cd placement-rag-assistant
   ```

2. **Create a virtual environment** (recommended)
   ```bash
   python -m venv venv
   source venv/bin/activate   # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

---

## ⚙️ Setup

1. **Get a Gemini API key**  
   Visit [Google AI Studio](https://makersuite.google.com/app/apikey) and create an API key.

2. **Create a `.env` file** in the project root:
   ```env
   GEMINI_API_KEY=your_api_key_here
   ```

3. **Directory structure** (automatically created when running):
   ```
   placement-rag-assistant/
   ├── data/                 # (optional) place PDFs here
   ├── vector_store/         # FAISS index saved here
   └── utils/                # all module code
   ```

---

## 🚀 Running Locally

```bash
streamlit run app.py
```

Open your browser at `http://localhost:8501` and start uploading documents!

---

## ☁️ Deployment (Streamlit Community Cloud)

1. Push your code to a GitHub repository.
2. Go to [Streamlit Cloud](https://streamlit.io/cloud), sign in with GitHub.
3. Click **New app**, select your repo, branch, and main file (`app.py`).
4. Add the `GEMINI_API_KEY` as a secret in the Streamlit Cloud settings.
5. Deploy! The app will be live in minutes.

---

## 📸 Screenshots

> *Placeholder – add your own screenshots here*

![Chat Interface](screenshots/chat.png)
*Main chat interface showing question and answer with sources*

![Sidebar Upload](screenshots/upload.png)
*Sidebar with file uploader and processing button*

![Sources Expand](screenshots/sources.png)
*Expanded sources showing filename and page number*

---

## 🔮 Future Improvements

- [ ] Support for `.docx`, `.txt` files.
- [ ] Persistent chat history across sessions.
- [ ] User authentication (to save personalized stores).
- [ ] Fine‑tuned chunk size and retrieval parameters.
- [ ] Option to clear/delete uploaded documents.
- [ ] Multi‑language support.

---

## 🤝 Contributing

Pull requests are welcome! For major changes, please open an issue first to discuss what you would like to change.

---

## 📄 License

[MIT](LICENSE)

---

## 🙏 Acknowledgements

- [LangChain](https://langchain.com/)
- [Google Gemini](https://ai.google.dev/)
- [Streamlit](https://streamlit.io/)
- [HuggingFace](https://huggingface.co/) for the embedding model

---

**Happy Preparing!** 🎯
```