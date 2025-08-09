from fastapi.responses import JSONResponse
from api.models.responses import ErrorResponse
import logging

logger = logging.getLogger(__name__)

def success_response(data: dict, message: str = "Success"):
    """Create standardized success response"""
    return {"success": True, "message": message, **data}

def error_response(error: str, details: str = None, error_code: str = None):
    """Create standardized error response"""
    logger.error(f"API Error: {error} - {details}")
    return ErrorResponse(
        error=error,
        details=details,
        error_code=error_code
    ).dict()

def create_error_response(status_code: int, error: str, details: str = None):
    """Create JSON error response"""
    return JSONResponse(
        status_code=status_code,
        content=error_response(error, details)
    )