from fastapi import APIRouter, Depends, HTTPException
from api.dependencies import get_rag_system, get_processing_timer
from api.services.query_service import QueryService
from api.models.requests import QueryRequest, QueryType
from api.models.responses import (
    QueryResponse,
    CrossDocumentAnalysisResponse,
    TemporalTrendResponse
)
from api.utils.exceptions import QueryProcessingError

router = APIRouter(prefix="/queries", tags=["Queries"])

@router.post("/", response_model=QueryResponse)
async def process_query(
    request: QueryRequest,
    rag_system=Depends(get_rag_system),
    timer=Depends(get_processing_timer)
):
    """Process a query (regular with memory)"""
    
    try:
        service = QueryService(rag_system)
        
        result = service.process_query(
            query=request.query,
            query_type=QueryType.REGULAR,
            session_id=request.session_id,
            n_results=request.n_results
        )
        
        return QueryResponse(
            success=True,
            processing_time_ms=timer(),
            **result
        )
        
    except QueryProcessingError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Query processing failed: {str(e)}")

@router.post("/cross-document", response_model=CrossDocumentAnalysisResponse)
async def cross_document_analysis(
    request: QueryRequest,
    rag_system=Depends(get_rag_system),
    timer=Depends(get_processing_timer)
):
    """Perform cross-document analysis"""
    
    try:
        service = QueryService(rag_system)
        
        result = service.process_query(
            query=request.query,
            query_type=QueryType.CROSS_DOCUMENT,
            document_fingerprints=request.document_fingerprints
        )
        
        return CrossDocumentAnalysisResponse(
            success=True,
            processing_time_ms=timer(),
            **result
        )
        
    except QueryProcessingError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Cross-document analysis failed: {str(e)}")

@router.post("/temporal-trend", response_model=TemporalTrendResponse)
async def temporal_trend_analysis(
    request: QueryRequest,
    rag_system=Depends(get_rag_system),
    timer=Depends(get_processing_timer)
):
    """Perform temporal trend analysis"""
    
    try:
        service = QueryService(rag_system)
        
        result = service.process_query(
            query=request.query,
            query_type=QueryType.TEMPORAL_TREND,
            target_periods=request.target_periods
        )
        
        return TemporalTrendResponse(
            success=True,
            processing_time_ms=timer(),
            **result
        )
        
    except QueryProcessingError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Temporal analysis failed: {str(e)}")
