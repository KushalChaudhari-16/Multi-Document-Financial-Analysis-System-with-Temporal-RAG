from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict, Any
from enum import Enum

class QueryType(str, Enum):
    REGULAR = "regular"
    CROSS_DOCUMENT = "cross_document"
    TEMPORAL_TREND = "temporal_trend"

class QueryRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=1000, description="Query text")
    query_type: QueryType = Field(default=QueryType.REGULAR, description="Type of query")
    session_id: Optional[str] = Field(None, description="Session ID for memory")
    n_results: int = Field(default=5, ge=1, le=20, description="Number of results")
    document_fingerprints: Optional[List[str]] = Field(None, description="Specific documents for cross-document analysis")
    target_periods: Optional[List[str]] = Field(None, description="Target periods for temporal analysis")

class DocumentUploadRequest(BaseModel):
    document_name: Optional[str] = Field(None, description="Custom document name")
    force_reprocess: bool = Field(default=False, description="Force reprocessing if already exists")

class SessionCreateRequest(BaseModel):
    session_id: Optional[str] = Field(None, description="Custom session ID")

class DocumentFilterRequest(BaseModel):
    document_type: Optional[str] = Field(None, description="Filter by document type")
    fingerprints: Optional[List[str]] = Field(None, description="Specific document fingerprints")
    
    @validator('fingerprints')
    def validate_fingerprints(cls, v):
        if v and len(v) > 10:
            raise ValueError("Maximum 10 fingerprints allowed")
        return v
