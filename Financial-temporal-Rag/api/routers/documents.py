from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, Query
from typing import List, Optional
from api.dependencies import get_rag_system, validate_file_upload, get_processing_timer
from api.services.document_service import DocumentService
from api.models.requests import DocumentUploadRequest
from api.models.responses import (
    DocumentUploadResponse, 
    DocumentListResponse, 
    DocumentInfo
)
from api.utils.responses import error_response
from api.utils.exceptions import DocumentProcessingError, DocumentNotFoundError

router = APIRouter(prefix="/documents", tags=["Documents"])

@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = Depends(validate_file_upload),
    document_name: Optional[str] = None,
    force_reprocess: bool = False,
    rag_system=Depends(get_rag_system),
    timer=Depends(get_processing_timer)
):
    """Upload and process a PDF document"""
    
    try:
        service = DocumentService(rag_system)
        
        result = await service.upload_and_process_document(
            file=file,
            document_name=document_name,
            force_reprocess=force_reprocess
        )
        
        return DocumentUploadResponse(
            success=True,
            message="Document uploaded and processed successfully",
            processing_time_ms=timer(),
            **result
        )
        
    except DocumentProcessingError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.get("/", response_model=DocumentListResponse)
async def list_documents(
    document_type: Optional[str] = Query(None, description="Filter by document type"),
    rag_system=Depends(get_rag_system)
):
    """Get list of all documents"""
    
    try:
        service = DocumentService(rag_system)
        documents = service.get_documents(document_type)
        
        return DocumentListResponse(
            success=True,
            documents=documents,
            total_count=len(documents)
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve documents: {str(e)}")

@router.get("/{fingerprint}", response_model=DocumentInfo)
async def get_document(
    fingerprint: str,
    rag_system=Depends(get_rag_system)
):
    """Get document details by fingerprint"""
    
    try:
        service = DocumentService(rag_system)
        document = service.get_document_by_fingerprint(fingerprint)
        
        return document
        
    except DocumentNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve document: {str(e)}")

@router.delete("/{fingerprint}")
async def delete_document(
    fingerprint: str,
    rag_system=Depends(get_rag_system)
):
    """Delete document (placeholder - implement if needed)"""
    
    # This would require adding delete functionality to your RAG system
    return {"message": "Delete functionality not implemented yet"}