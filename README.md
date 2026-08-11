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

### Docker (both services)

```bash
cp backend/.env.example backend/.env    # then add your GOOGLE_API_KEY
docker compose up --build
```

Open [http://localhost:8080](http://localhost:8080). The frontend container (nginx) serves the built static site and reverse-proxies `/api/*` to the backend container, and the ChromaDB index persists in a named Docker volume across restarts.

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
- Update the frontend API base URL for production (or use a reverse proxy) — the bundled `frontend/nginx.conf` does this via `/api/*` -> `backend:8000` when running through `docker-compose.yml`.

## CI/CD

GitHub Actions (`.github/workflows/ci.yml`) runs on every push/PR:

1. **Backend** — installs dependencies, lints with `ruff`, boots the FastAPI app, and runs `backend/test_integration.py` against it.
2. **Frontend** — installs dependencies and runs the production build (`tsc -b && vite build`).
3. **Docker** — builds both the `backend/Dockerfile` and `frontend/Dockerfile` images to catch container-build regressions.
