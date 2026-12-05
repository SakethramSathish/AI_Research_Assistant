"""Pydantic request and response models for the Research API."""

from typing import List, Optional
from pydantic import BaseModel, Field, field_validator


class QueryReq(BaseModel):
    """Research pipeline request payload."""

    query: str = Field(..., min_length=1, max_length=500, description="Research topic or question")
    num_results: Optional[int] = Field(default=5, ge=1, le=10, description="Number of sources to fetch (1-10)")

    @field_validator("query")
    @classmethod
    def query_must_not_be_blank(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Research query must not be empty or whitespace.")
        return cleaned

    @field_validator("num_results")
    @classmethod
    def default_num_results(cls, value: Optional[int]) -> int:
        return 5 if value is None else value


class SearchResult(BaseModel):
    """Single search engine result item."""

    title: Optional[str] = None
    link: Optional[str] = None
    snippet: Optional[str] = None


class SourceSummary(BaseModel):
    """Summary of an individual retrieved document."""

    url: str = ""
    title: Optional[str] = None
    summary: str = ""


class ReferenceItem(BaseModel):
    """Citation reference entry."""

    url: str = ""
    title: Optional[str] = None


class ResearchResponse(BaseModel):
    """Complete research output returned by POST /research."""

    results: List[SearchResult]
    consolidated: str
    bullets: List[str]
    per_source: List[SourceSummary]
    references: List[ReferenceItem]
    llm_raw: Optional[str] = None
    pdf_b64: str


class HealthResponse(BaseModel):
    """Backend health and non-secret capability status."""

    status: str
    service: str
    version: str
    gemini_configured: bool
    search_provider: str
    model: str
