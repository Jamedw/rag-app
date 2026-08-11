# RAG Application

Full-stack Retrieval-Augmented Generation app: ingest web URLs, store embeddings in ChromaDB, and chat with Gemini over your indexed content.

## Stack

- **Frontend:** React 18 + TypeScript + Vite
- **Backend:** FastAPI + LangChain
- **Vector DB:** ChromaDB
- **LLM & Embeddings:** Google Gemini

## Prerequisites

- Python 3.11+
- Node.js 18+
- [Gemini API key](https://aistudio.google.com/app/apikey)

## Setup

### Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt
copy .env.example .env          # then add your GOOGLE_API_KEY
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open [http://localhost:5173](http://localhost:5173).

## Usage

1. Paste one or more URLs (one per line) and click **Index URLs**.
2. Wait for indexing to complete.
3. Ask questions in the chat panel. Answers include source citations.

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/health` | Health check |
| POST | `/api/ingest` | Index URLs `{ "urls": ["https://..."] }` |
| GET | `/api/sources` | List indexed sources |
| POST | `/api/chat` | Ask a question `{ "question": "..." }` |
| DELETE | `/api/sources` | Clear the vector store |

## Environment Variables

| Variable | Required | Default |
|----------|----------|---------|
| `GOOGLE_API_KEY` | Yes | — |
| `CHROMA_DIR` | No | `./chroma_db` |
| `GEMINI_MODEL` | No | `gemini-2.0-flash` |
| `EMBEDDING_MODEL` | No | `models/gemini-embedding-001` |

## Production Notes

- Deploy the FastAPI backend (e.g. Railway, Render) and set `GOOGLE_API_KEY`.
- Build the frontend with `npm run build` and serve static files or deploy to Vercel/Netlify.
- Update the frontend API base URL for production (or use a reverse proxy).
