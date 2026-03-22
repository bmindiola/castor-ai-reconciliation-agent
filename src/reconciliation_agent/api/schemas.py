"""Request/Response Pydantic models for the API."""

from pydantic import BaseModel, Field


class QueryRequest(BaseModel):
    prompt: str = Field(..., min_length=1, max_length=2000, description="User query")
    session_id: str | None = Field(
        default=None, description="Session ID for conversation continuity"
    )


class DiscrepancyDetail(BaseModel):
    order_id: str
    tax_name: str
    expected: str
    actual: str
    difference: str


class QueryResponse(BaseModel):
    answer: str
    session_id: str
    discrepancies: list[DiscrepancyDetail] = Field(default_factory=list)
    sources: list[dict] = Field(default_factory=list)


class StreamEvent(BaseModel):
    event: str = Field(description="Event type: token, status, error, done")
    data: str = Field(description="Event payload")


class ErrorResponse(BaseModel):
    detail: str
    error_code: str | None = None
