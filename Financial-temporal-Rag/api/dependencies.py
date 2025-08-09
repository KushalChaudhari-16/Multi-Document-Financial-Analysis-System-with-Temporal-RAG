from fastapi import Depends, HTTPException, UploadFile, File
from api.config import settings
from api.utils.exceptions import create_http_exception
from src.rag.rag_system import RAGSystem
from src.core.config import ProjectConfig
import os
import time
from typing import Optional

# Global RAG system instance
_rag_system: Optional[RAGSystem] = None

def get_rag_system() -> RAGSystem:
    """Get RAG system instance (singleton)"""
    global _rag_system
    
    if _rag_system is None:
        try:
            config = ProjectConfig()
            api_key = config.get_api_key()
            if not api_key:
                raise ValueError("GEMINI_API_KEY not found in environment")
            
            _rag_system = RAGSystem(api_key)
        except Exception as e:
            raise create_http_exception(500, f"Failed to initialize RAG system: {str(e)}")
    
    return _rag_system

def validate_file_upload(file: UploadFile = File(...)) -> UploadFile:
    """Validate uploaded file"""
    
    # Check file extension
    if not any(file.filename.lower().endswith(ext) for ext in settings.allowed_file_extensions):
        raise create_http_exception(
            400, 
            f"Invalid file type. Allowed: {', '.join(settings.allowed_file_extensions)}"
        )
    
    # Check file size (if available)
    if hasattr(file, 'size') and file.size:
        max_size = settings.max_file_size_mb * 1024 * 1024
        if file.size > max_size:
            raise create_http_exception(
                413, 
                f"File too large. Maximum size: {settings.max_file_size_mb}MB"
            )
    
    return file

def get_processing_timer():
    """Get processing timer for performance tracking"""
    start_time = time.time()
    
    def get_elapsed_ms() -> int:
        return int((time.time() - start_time) * 1000)
    
    return get_elapsed_ms
