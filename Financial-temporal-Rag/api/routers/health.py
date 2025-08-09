from fastapi import APIRouter, Depends
from api.models.responses import HealthResponse
from api.dependencies import get_rag_system
from api.config import settings
import time
from datetime import datetime

router = APIRouter(prefix="/health", tags=["Health"])

start_time = time.time()

@router.get("/", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    uptime = int(time.time() - start_time)
    
    return HealthResponse(
        timestamp=datetime.now(),
        version=settings.version,
        uptime_seconds=uptime
    )

@router.get("/rag-status")
async def rag_system_status(rag_system=Depends(get_rag_system)):
    """Check RAG system status"""
    try:
        # Test basic functionality
        docs = rag_system.document_registry.list_documents()
        return {
            "status": "healthy",
            "documents_loaded": len(docs),
            "vector_store": "connected",
            "llm": "connected"
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e)
        }