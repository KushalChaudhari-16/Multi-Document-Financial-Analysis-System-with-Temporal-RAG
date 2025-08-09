from fastapi import APIRouter, Depends, HTTPException
from api.dependencies import get_rag_system
from api.services.session_service import SessionService
from api.models.requests import SessionCreateRequest
from api.models.responses import SessionResponse, SessionSummaryResponse
from api.utils.exceptions import SessionNotFoundError

router = APIRouter(prefix="/sessions", tags=["Sessions"])

@router.post("/", response_model=SessionResponse)
async def create_session(
    request: SessionCreateRequest = SessionCreateRequest(),
    rag_system=Depends(get_rag_system)
):
    """Create a new session"""
    
    try:
        service = SessionService(rag_system)
        session_id = service.create_session(request.session_id)
        
        return SessionResponse(
            success=True,
            session_id=session_id
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create session: {str(e)}")

@router.get("/{session_id}/summary", response_model=SessionSummaryResponse)
async def get_session_summary(
    session_id: str,
    rag_system=Depends(get_rag_system)
):
    """Get session summary"""
    
    try:
        service = SessionService(rag_system)
        summary = service.get_session_summary(session_id)
        
        return SessionSummaryResponse(
            success=True,
            **summary
        )
        
    except SessionNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve session: {str(e)}")

@router.get("/{session_id}/validate")
async def validate_session(
    session_id: str,
    rag_system=Depends(get_rag_system)
):
    """Validate if session exists"""
    
    try:
        service = SessionService(rag_system)
        is_valid = service.validate_session(session_id)
        
        return {
            "success": True,
            "session_id": session_id,
            "is_valid": is_valid
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Session validation failed: {str(e)}")
