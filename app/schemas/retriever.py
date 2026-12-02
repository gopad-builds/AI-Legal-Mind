from pydantic import BaseModel, Field

class SearchRequest(BaseModel):
    query: str = Field(..., min_length=1)
    top_k: int = Field(default=5, ge=1, le=20)


class ChunkResult(BaseModel):
    chunk_id: str
    chunk_text: str
    document_id: str
    court_name: str | None
    case_number: str | None
    original_filename: str
    section_name: str | None
    page_numbers: str | None
    paragraph_numbers: str | None
    similarity_score: float


class SearchResponse(BaseModel):
    query: str
    results: list[ChunkResult]