from fastapi import HTTPException
from typing import Optional

class RAGException(Exception):
    """Base exception for RAG system"""
    def __init__(self, message: str, error_code: Optional[str] = None):
        self.message = message
        self.error_code = error_code
        super().__init__(self.message)

class DocumentNotFoundError(RAGException):
    """Document not found exception"""
    pass

class SessionNotFoundError(RAGException):
    """Session not found exception"""
    pass

class DocumentProcessingError(RAGException):
    """Document processing exception"""
    pass

class QueryProcessingError(RAGException):
    """Query processing exception"""
    pass

def create_http_exception(status_code: int, message: str, error_code: Optional[str] = None):
    """Create standardized HTTP exception"""
    return HTTPException(
        status_code=status_code,
        detail={
            "success": False,
            "error": message,
            "error_code": error_code
        }
    )
