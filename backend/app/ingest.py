import logging
from urllib.parse import urlparse

from langchain_community.document_loaders import WebBaseLoader
from langchain_community.vectorstores import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.config import (
    CHROMA_DIR,
    CHUNK_OVERLAP,
    CHUNK_SIZE,
    COLLECTION_NAME,
    EMBEDDING_MODEL,
    require_api_key,
)

logger = logging.getLogger(__name__)


class IngestError(Exception):
    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.status_code = status_code


def _validate_url(url: str) -> str:
    parsed = urlparse(url.strip())
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise IngestError(f"Invalid URL: {url}")
    return url.strip()


def _get_embeddings() -> GoogleGenerativeAIEmbeddings:
    return GoogleGenerativeAIEmbeddings(
        model=EMBEDDING_MODEL,
        google_api_key=require_api_key(),
    )


def get_vectorstore() -> Chroma:
    return Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=_get_embeddings(),
        persist_directory=CHROMA_DIR,
    )


def _load_url(url: str):
    try:
        loader = WebBaseLoader(url)
        docs = loader.load()
    except Exception as exc:
        raise IngestError(f"Failed to load {url}: {exc}", status_code=422) from exc

    if not docs or not any(doc.page_content.strip() for doc in docs):
        raise IngestError(f"No content found at {url}", status_code=422)

    for doc in docs:
        doc.metadata["source"] = url

    return docs


def _delete_source(vectorstore: Chroma, url: str) -> None:
    # Best-effort: re-indexing a URL that was never previously ingested is not
    # an error, so any backend failure here should not abort the ingest call.
    try:
        vectorstore.delete(where={"source": url})
    except Exception as exc:  # noqa: BLE001
        logger.warning("Failed to delete existing chunks for %s: %s", url, exc)


def ingest_urls(urls: list[str]) -> dict:
    validated = [_validate_url(url) for url in urls]
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
    )

    all_chunks = []
    indexed_urls = []

    for url in validated:
        docs = _load_url(url)
        chunks = splitter.split_documents(docs)
        if not chunks:
            raise IngestError(f"No chunks produced from {url}", status_code=422)

        vectorstore = get_vectorstore()
        _delete_source(vectorstore, url)
        vectorstore.add_documents(chunks)
        indexed_urls.append(url)
        all_chunks.extend(chunks)

    return {
        "indexed_urls": indexed_urls,
        "chunk_count": len(all_chunks),
    }


def list_sources() -> list[dict]:
    vectorstore = get_vectorstore()
    collection = vectorstore._collection
    result = collection.get(include=["metadatas"])

    counts: dict[str, int] = {}
    for metadata in result.get("metadatas") or []:
        if metadata and "source" in metadata:
            source = metadata["source"]
            counts[source] = counts.get(source, 0) + 1

    return [{"url": url, "chunk_count": count} for url, count in sorted(counts.items())]


def clear_sources() -> None:
    vectorstore = get_vectorstore()
    collection = vectorstore._collection
    result = collection.get(include=[])
    ids = result.get("ids") or []
    if ids:
        vectorstore.delete(ids=ids)
