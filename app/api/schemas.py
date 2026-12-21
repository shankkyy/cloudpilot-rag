from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    session_id: str = Field(min_length=1, max_length=128)
    question: str = Field(min_length=1, max_length=8000)


class SourceItem(BaseModel):
    label: str
    source: str
    page: int | None = None
    chunk_id: str | None = None


class ChatResponse(BaseModel):
    session_id: str
    answer: str
    sources: list[SourceItem]


class UploadResponse(BaseModel):
    filename: str
    chunks_indexed: int
    message: str
