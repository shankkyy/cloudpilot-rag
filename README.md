# CloudPilot RAG

AWS knowledge assistant with a FastAPI backend and a separate static frontend.

## Requirements
- Python 3.11+
- A Google Gemini API key
- Optional: Docker, for the production-style stack with Postgres

## Setup

```bash
python -m venv venv
source venv/bin/activate
pip install -r backend/requirements.txt
cp .env.example .env
```

Set `GOOGLE_API_KEY` and `APP_API_KEY` in `.env`. Keep `.env` out of git. On a host, set the same values as environment variables.

## Run locally

Backend:

```bash
cd backend
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Frontend, in another terminal:

```bash
python -m http.server 5173 --directory frontend
```

Open http://127.0.0.1:5173 and paste `APP_API_KEY`.

## Production

```bash
docker compose up --build
```

This starts Postgres, one backend replica with persistent Chroma and document volumes, and the frontend on port 5173. Use one backend replica: Chroma is local disk, not a shared cluster.

Put TLS in front of the stack with your host or reverse proxy.

## API
- `GET /health` (public)
- `POST /documents/upload` (header `X-API-Key`, multipart field `file`)
- `POST /chat` (header `X-API-Key`, JSON: `{"session_id":"demo-session","question":"How can I reduce EC2 costs?"}`)

## Notes
- If `DATABASE_URL` is set, chat history is stored in Postgres. Otherwise it stays in memory.
- Startup indexes only chunks that are not already in Chroma.
- Chat and upload are rate limited per client IP.
- Client errors do not include internal exception text.
