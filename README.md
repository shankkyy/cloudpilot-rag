# CloudPilot RAG MVP

A modular AWS knowledge assistant built with FastAPI, LangGraph, ChromaDB, Google Gemini, and hybrid retrieval (vector similarity + BM25).

## Requirements
- Python 3.11+
- A Google Gemini API key

## Setup

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

Add your Gemini API key to `.env` as `GOOGLE_API_KEY`.

## Add preloaded knowledge
Put PDF, TXT, or Markdown files under `data/documents/` (subfolders are supported). The app indexes them on startup.

## Run

```bash
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/ for the chat UI, or http://127.0.0.1:8000/docs for the API.

## API
- `GET /health`
- `POST /documents/upload` (multipart field: `file`)
- `POST /chat` (JSON: `{"session_id":"demo-session","question":"How can I reduce EC2 costs?"}`)

Use the same `session_id` to continue a conversation. Use a different ID for a separate conversation.

## Important MVP limitations
- LangGraph uses `InMemorySaver`: conversation history is lost when the process restarts and is not shared across multiple workers. Replace it with a PostgreSQL checkpointer before production deployment.
- ChromaDB is persistent on local disk. Back up its directory and do not share a single local persistence directory across multiple application replicas.
- BM25 is rebuilt from the Chroma collection on startup and after ingestion. This is intentionally simple; for larger corpora, move to a durable lexical index.
- The MVP has no authentication or tenant isolation. Do not expose it publicly or upload confidential customer data until those controls are implemented.
- AWS pricing and cost figures are not part of this MVP. It answers from the documents you provide.
