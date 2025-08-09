from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from api.config import settings
from api.middleware import setup_middleware
from api.routers import health, documents, queries, sessions
from api.utils.responses import create_error_response
import logging
import os

# Setup logging
logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

# Create uploads directory
os.makedirs(settings.upload_directory, exist_ok=True)
os.makedirs("logs", exist_ok=True)

# Create FastAPI app
app = FastAPI(
    title=settings.app_name,
    version=settings.version,
    description="REST API for Financial Temporal RAG System",
    docs_url="/docs" if settings.debug else None,
    redoc_url="/redoc" if settings.debug else None
)

# Setup middleware
setup_middleware(app)

# Include routers
app.include_router(health.router)
app.include_router(documents.router)
app.include_router(queries.router)
app.include_router(sessions.router)

# Global exception handler
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Handle HTTP exceptions"""
    return create_error_response(
        status_code=exc.status_code,
        error=str(exc.detail)
    )

@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Handle general exceptions"""
    logging.error(f"Unhandled exception: {str(exc)}")
    return create_error_response(
        status_code=500,
        error="Internal server error",
        details=str(exc) if settings.debug else None
    )

# Root endpoint
@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": f"Welcome to {settings.app_name}",
        "version": settings.version,
        "docs": "/docs" if settings.debug else "disabled",
        "health": "/health"
    }

if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "api.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        log_level=settings.log_level.lower()
    )