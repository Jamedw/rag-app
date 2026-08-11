import time

from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_google_genai import ChatGoogleGenerativeAI

from app.config import GEMINI_MODEL, RETRIEVAL_K, require_api_key
from app.ingest import get_vectorstore


def _format_docs(docs: list[Document]) -> str:
    parts = []
    for i, doc in enumerate(docs, start=1):
        source = doc.metadata.get("source", "unknown")
        parts.append(f"[{i}] Source: {source}\n{doc.page_content}")
    return "\n\n".join(parts)


def _invoke_with_retry(chain, question: str, max_retries: int = 3) -> str:
    last_error = None
    for attempt in range(max_retries):
        try:
            return chain.invoke(question)
        except Exception as exc:
            last_error = exc
            if "429" in str(exc) and attempt < max_retries - 1:
                time.sleep(2 ** attempt)
                continue
            raise
    raise last_error  # type: ignore[misc]


def ask_question(question: str) -> dict:
    vectorstore = get_vectorstore()
    retriever = vectorstore.as_retriever(search_kwargs={"k": RETRIEVAL_K})

    llm = ChatGoogleGenerativeAI(
        model=GEMINI_MODEL,
        google_api_key=require_api_key(),
        temperature=0.2,
    )

    prompt = ChatPromptTemplate.from_template(
        """You are a helpful assistant. Answer the question using ONLY the context below.
If the context does not contain enough information, say you don't know.
Cite the source URLs inline when referencing specific facts.

Context:
{context}

Question: {question}

Answer:"""
    )

    chain = (
        {
            "context": retriever | _format_docs,
            "question": RunnablePassthrough(),
        }
        | prompt
        | llm
        | StrOutputParser()
    )

    retrieved_docs = retriever.invoke(question)
    if not retrieved_docs:
        return {
            "answer": "No indexed content found. Please index some URLs first.",
            "sources": [],
        }

    answer = _invoke_with_retry(chain, question)
    sources = list(dict.fromkeys(
        doc.metadata.get("source", "")
        for doc in retrieved_docs
        if doc.metadata.get("source")
    ))

    return {"answer": answer, "sources": sources}
