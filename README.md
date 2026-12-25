# MedAssist Healthcare RAG API

An enterprise-ready **Retrieval-Augmented Generation (RAG)** backend API and Streamlit chat interface for clinical operations and medical billing teams. Authorized staff can query internal Standard Operating Procedures (SOPs) in plain English and receive grounded, citation-backed answers with zero hallucinations.

## Architecture & Workflow
1. **Document Ingestion (`src/ingest.py`):** Extracts text from healthcare SOP PDFs, splits it into 500-character overlapping chunks, generates 1,536-dimensional embeddings using **Google Gemini (`gemini-embedding-001`)**, and upserts vectors with page metadata into **Pinecone**.
2. **Security & Compliance (`src/security.py`):** Enforces **Role-Based Access Control (RBAC)** via `x-user-role` headers (`claims_processor`, `clinical_ops`, `admin`) and logs every authorized query and unauthorized attempt to `audit.log`.
3. **RAG Query Engine (`src/rag_engine.py`):** Embeds incoming questions, retrieves matching SOP chunks from Pinecone via cosine similarity, and prompts **Gemini (`gemini-3.5-flash-lite`)** with strict grounding rules to prevent hallucinations.
4. **REST API (`src/main.py`):** Exposes `/query` and `/` health-check endpoints via **FastAPI** with interactive Swagger UI docs at `/docs`.
5. **Chat UI (`app.py`):** A **Streamlit** frontend that connects to the FastAPI backend and lets users test RBAC roles live.

## Tech Stack
* **Backend & UI:** Python, FastAPI, Uvicorn, Streamlit
* **LLM & Embeddings:** Google Gemini API (`gemini-3.5-flash-lite`, `gemini-embedding-001`)
* **Vector Database:** Pinecone (Serverless, Cosine Similarity, 1536 dimensions)
* **Document Processing:** PyPDF, LangChain Text Splitters
* **Security:** Header-based RBAC, Compliance Audit Logging, `.env` Secret Management

## Project Documentation
Full architecture diagrams, implementation walkthrough, and live test screenshots are available in [`doc/Medassist chatbot_RAG_project.pdf`](doc/Medassist%20chatbot_RAG_project.pdf).

## Local Setup & Usage

1. **Clone the repository & create a virtual environment:**
   ```bash
   git clone [https://github.com/gandhirahul0637-cmyk/medassist-rag-api.git](https://github.com/gandhirahul0637-cmyk/medassist-rag-api.git)
   cd medassist-rag-api
   python -m venv venv
   venv\Scripts\activate