from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime

class DocumentInfo(BaseModel):
    fingerprint: str
    document_name: str
    document_type: str
    total_chunks: int
    registration_date: str
    entities: Dict[str, List[str]] = Field(default_factory=dict)

class SearchResult(BaseModel):
    content: str
    metadata: Dict[str, Any]
    similarity_score: float
    final_score: float
    temporal_periods: List[str] = Field(default_factory=list)
    temporal_confidence: float = 0.0

class QueryResponse(BaseModel):
    success: bool
    session_id: str
    query: str
    enhanced_query: Optional[str] = None
    query_type: str
    results: List[SearchResult]
    response: str
    confidence_score: float
    sources_used: int
    processing_time_ms: int
    session_context: Optional[Dict[str, Any]] = None
    causal_insights: List[str] = Field(default_factory=list)

class CrossDocumentAnalysisResponse(BaseModel):
    success: bool
    query: str
    documents_analyzed: int
    cross_document_insights: Dict[str, Any]
    results: List[SearchResult]
    response: str
    confidence_score: float
    processing_time_ms: int

class TemporalTrendResponse(BaseModel):
    success: bool
    query: str
    periods_analyzed: List[str]
    period_results: Dict[str, Any]
    trend_insights: List[str]
    response: str
    confidence_score: float
    processing_time_ms: int

class DocumentUploadResponse(BaseModel):
    success: bool
    message: str
    document_fingerprint: Optional[str] = None
    document_name: str
    chunks_processed: int = 0
    processing_time_ms: int

class SessionResponse(BaseModel):
    success: bool
    session_id: str
    message: str = "Session created successfully"

class SessionSummaryResponse(BaseModel):
    success: bool
    session_id: str
    duration_hours: float
    total_queries: int
    focused_documents: List[str]
    temporal_focus: Dict[str, int]
    themes: List[str]
    recent_queries: List[str]

class DocumentListResponse(BaseModel):
    success: bool
    documents: List[DocumentInfo]
    total_count: int

class HealthResponse(BaseModel):
    status: str = "healthy"
    timestamp: datetime
    version: str
    uptime_seconds: int

class ErrorResponse(BaseModel):
    success: bool = False
    error: str
    details: Optional[str] = None
    error_code: Optional[str] = None