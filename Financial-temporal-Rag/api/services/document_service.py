import os
import tempfile
from typing import List, Optional, Dict
from fastapi import UploadFile
from src.rag.rag_system import RAGSystem
from src.processing.pdf_extractor import PDFExtractor
from src.processing.document_processor import DocumentProcessor
from api.utils.exceptions import DocumentProcessingError, DocumentNotFoundError
from api.models.responses import DocumentInfo, DocumentUploadResponse

class DocumentService:
    """Service for document operations"""
    
    def __init__(self, rag_system: RAGSystem):
        self.rag_system = rag_system
        self.pdf_extractor = PDFExtractor()
        self.document_processor = DocumentProcessor()
    
    async def upload_and_process_document(
        self, 
        file: UploadFile, 
        document_name: Optional[str] = None,
        force_reprocess: bool = False
    ) -> Dict:
        """Upload and process a document"""
        
        temp_path = None
        try:
            # Save uploaded file temporarily
            with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as temp_file:
                temp_path = temp_file.name
                content = await file.read()
                temp_file.write(content)
            
            # Extract content from PDF
            extracted_content = self.pdf_extractor.extract_content(temp_path)
            
            # Process into chunks
            chunks = self.document_processor.process_document(extracted_content)
            
            if not chunks:
                raise DocumentProcessingError("No content could be extracted from the document")
            
            # Add to RAG system
            final_doc_name = document_name or os.path.splitext(file.filename)[0]
            fingerprint = self.rag_system.add_document(temp_path, chunks, final_doc_name)
            
            return {
                "document_fingerprint": fingerprint,
                "document_name": final_doc_name,
                "chunks_processed": len(chunks)
            }
            
        except Exception as e:
            raise DocumentProcessingError(f"Failed to process document: {str(e)}")
        
        finally:
            # Clean up temporary file
            if temp_path and os.path.exists(temp_path):
                try:
                    os.unlink(temp_path)
                except:
                    pass
    
    def get_documents(self, document_type: Optional[str] = None) -> List[DocumentInfo]:
        """Get list of documents"""
        try:
            docs = self.rag_system.document_registry.list_documents()
            
            if document_type:
                docs = [doc for doc in docs if doc.get('document_type') == document_type]
            
            return [DocumentInfo(**doc) for doc in docs]
        
        except Exception as e:
            raise DocumentProcessingError(f"Failed to retrieve documents: {str(e)}")
    
    def get_document_by_fingerprint(self, fingerprint: str) -> DocumentInfo:
        """Get document by fingerprint"""
        try:
            registry = self.rag_system.document_registry.registry
            
            if fingerprint not in registry:
                raise DocumentNotFoundError(f"Document with fingerprint {fingerprint} not found")
            
            doc_data = registry[fingerprint]
            return DocumentInfo(**doc_data)
        
        except DocumentNotFoundError:
            raise
        except Exception as e:
            raise DocumentProcessingError(f"Failed to retrieve document: {str(e)}")
