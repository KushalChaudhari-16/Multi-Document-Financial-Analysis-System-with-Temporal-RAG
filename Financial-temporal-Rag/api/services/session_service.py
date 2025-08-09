from typing import Optional, Dict
from src.rag.rag_system import RAGSystem
from api.utils.exceptions import SessionNotFoundError

class SessionService:
    """Service for session operations"""
    
    def __init__(self, rag_system: RAGSystem):
        self.rag_system = rag_system
    
    def create_session(self, session_id: Optional[str] = None) -> str:
        """Create new session"""
        try:
            return self.rag_system.session_manager.create_session(session_id)
        except Exception as e:
            raise SessionNotFoundError(f"Failed to create session: {str(e)}")
    
    def get_session_summary(self, session_id: str) -> Dict:
        """Get session summary"""
        try:
            summary = self.rag_system.get_session_summary(session_id)
            
            if not summary:
                raise SessionNotFoundError(f"Session {session_id} not found")
            
            return summary
        
        except SessionNotFoundError:
            raise
        except Exception as e:
            raise SessionNotFoundError(f"Failed to retrieve session: {str(e)}")
    
    def validate_session(self, session_id: str) -> bool:
        """Validate if session exists"""
        try:
            session = self.rag_system.session_manager.get_session(session_id)
            return session is not None
        except:
            return False