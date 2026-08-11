from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.config import CORS_ORIGINS, GOOGLE_API_KEY
from app.ingest import IngestError, clear_sources, ingest_urls, list_sources
from app.rag import ask_question
from app.schemas import (
    ChatRequest,
    ChatResponse,
    HealthResponse,
    IngestRequest,
    IngestResponse,
    SourceInfo,
    SourcesResponse,
)

app = FastAPI(title="RAG API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health", response_model=HealthResponse)
def health():
    return HealthResponse(status="ok")


@app.post("/api/ingest", response_model=IngestResponse)
def ingest(request: IngestRequest):
    if not GOOGLE_API_KEY:
        raise HTTPException(
            status_code=503,
            detail="GOOGLE_API_KEY is not configured. Set it in backend/.env",
        )
    try:
        result = ingest_urls(request.urls)
    except IngestError as exc:
        raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    return IngestResponse(**result)


@app.get("/api/sources", response_model=SourcesResponse)
def sources():
    if not GOOGLE_API_KEY:
        raise HTTPException(
            status_code=503,
            detail="GOOGLE_API_KEY is not configured. Set it in backend/.env",
        )
    try:
        items = list_sources()
    except ValueError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    return SourcesResponse(sources=[SourceInfo(**item) for item in items])


@app.delete("/api/sources")
def delete_sources():
    if not GOOGLE_API_KEY:
        raise HTTPException(
            status_code=503,
            detail="GOOGLE_API_KEY is not configured. Set it in backend/.env",
        )
    try:
        clear_sources()
    except ValueError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    return {"status": "cleared"}


@app.post("/api/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    if not GOOGLE_API_KEY:
        raise HTTPException(
            status_code=503,
            detail="GOOGLE_API_KEY is not configured. Set it in backend/.env",
        )
    try:
        result = ask_question(request.question)
    except ValueError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"LLM error: {exc}") from exc
    return ChatResponse(**result)
