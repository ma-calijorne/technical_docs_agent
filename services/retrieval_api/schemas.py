from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class SearchFilters(BaseModel):
    document_type: Optional[str] = None
    discipline: Optional[str] = None
    operational_unit: Optional[str] = None
    status: Optional[str] = "VIGENTE"


class SearchRequest(BaseModel):
    query: str = Field(..., min_length=3)
    filters: SearchFilters = Field(default_factory=SearchFilters)
    top_k: int = Field(default=8, ge=1, le=20)


class SearchResult(BaseModel):
    chunk_id: str
    document_id: str
    chunk_text: str
    similarity: float
    page_number: Optional[int] = None
    section_title: Optional[str] = None
    document_title: str
    document_code: Optional[str] = None
    document_type: Optional[str] = None
    discipline: Optional[str] = None
    operational_unit: Optional[str] = None
    revision: Optional[str] = None
    status: Optional[str] = None
    source_uri: Optional[str] = None


class SearchResponse(BaseModel):
    status: str
    query: str
    results: List[Dict[str, Any]]
