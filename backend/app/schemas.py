from pydantic import BaseModel, Field


class IngestRequest(BaseModel):
    urls: list[str] = Field(..., min_length=1)


class IngestResponse(BaseModel):
    indexed_urls: list[str]
    chunk_count: int


class ChatRequest(BaseModel):
    question: str = Field(..., min_length=1)


class ChatResponse(BaseModel):
    answer: str
    sources: list[str]


class SourceInfo(BaseModel):
    url: str
    chunk_count: int


class SourcesResponse(BaseModel):
    sources: list[SourceInfo]


class HealthResponse(BaseModel):
    status: str
