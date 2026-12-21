from pydantic import BaseModel, Field


class AIAskRequest(BaseModel):
    store_id: int
    question: str = Field(min_length=3)
    top_k: int = Field(default=5, ge=1, le=10)


class AIRagChunk(BaseModel):
    chunk_id: str
    source_type: str
    title: str
    content: str
    score: float
    source: str | None = None
    scope: str | None = None


class AIAskResponse(BaseModel):
    answer: str
    store_id: int
    store_name: str
    used_llm: bool
    retrieval_strategy: str
    context_chunks: list[AIRagChunk]
    suggestions: list[str]
