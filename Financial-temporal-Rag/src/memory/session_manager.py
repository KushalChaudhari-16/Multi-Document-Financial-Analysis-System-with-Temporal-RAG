from datetime import datetime, timedelta
from typing import Dict, List, Optional
from collections import deque
import hashlib
import time

class SessionManager:
    """Simplified session memory management"""
    
    def __init__(self, max_sessions: int = 10, ttl_hours: int = 24):
        self.max_sessions = max_sessions
        self.ttl_hours = ttl_hours
        self.sessions = {}
        self.session_order = deque(maxlen=max_sessions)
    
    def create_session(self, session_id: Optional[str] = None) -> str:
        """Create new session"""
        if not session_id:
            session_id = self._generate_session_id()
        
        session_data = {
            'session_id': session_id,
            'created_at': datetime.now(),
            'last_accessed': datetime.now(),
            'query_history': [],
            'document_focus': set(),
            'temporal_context': {},
            'themes': set()
        }
        
        self.sessions[session_id] = session_data
        self.session_order.append(session_id)
        self._cleanup_old_sessions()
        
        return session_id
    
    def get_session(self, session_id: str) -> Optional[Dict]:
        """Get session data"""
        if session_id in self.sessions:
            session = self.sessions[session_id]
            session['last_accessed'] = datetime.now()
            return session
        return None
    
    def add_query(self, session_id: str, query: str, results: List[Dict]):
        """Add query to session history"""
        session = self.get_session(session_id)
        if not session:
            return
        
        # Extract information from results
        documents = set()
        periods = set()
        
        for result in results:
            metadata = result.get('metadata', {})
            doc_name = metadata.get('document_name')
            if doc_name:
                documents.add(doc_name)
            
            temporal_periods = result.get('temporal_periods', [])
            periods.update(temporal_periods)
        
        # Update session
        query_entry = {
            'timestamp': datetime.now().isoformat(),
            'query': query,
            'documents_used': list(documents),
            'temporal_periods': list(periods),
            'result_count': len(results)
        }
        
        session['query_history'].append(query_entry)
        session['document_focus'].update(documents)
        
        # Update temporal context
        for period in periods:
            session['temporal_context'][period] = session['temporal_context'].get(period, 0) + 1
        
        # Extract themes
        themes = self._extract_themes(query)
        session['themes'].update(themes)
    
    def get_context(self, session_id: str) -> Dict:
        """Get session context for query enhancement"""
        session = self.get_session(session_id)
        if not session:
            return {}
        
        recent_queries = session['query_history'][-5:]
        
        return {
            'session_duration': (datetime.now() - session['created_at']).total_seconds() / 3600,
            'total_queries': len(session['query_history']),
            'recent_queries': [q['query'] for q in recent_queries],
            'focused_documents': list(session['document_focus']),
            'temporal_focus': dict(sorted(session['temporal_context'].items(), 
                                        key=lambda x: x[1], reverse=True)[:5]),
            'themes': list(session['themes'])
        }
    
    def _generate_session_id(self) -> str:
        """Generate unique session ID"""
        timestamp = str(int(time.time()))
        return hashlib.md5(f"session_{timestamp}".encode()).hexdigest()[:12]
    
    def _extract_themes(self, query: str) -> List[str]:
        """Extract themes from query"""
        themes = []
        query_lower = query.lower()
        
        theme_keywords = {
            'risk': ['risk', 'npa', 'npl', 'credit', 'default'],
            'performance': ['revenue', 'profit', 'earnings', 'roe', 'roa'],
            'comparison': ['compare', 'versus', 'vs', 'against'],
            'trends': ['trend', 'increasing', 'decreasing', 'improving']
        }
        
        for theme, keywords in theme_keywords.items():
            if any(keyword in query_lower for keyword in keywords):
                themes.append(theme)
        
        return themes
    
    def _cleanup_old_sessions(self):
        """Remove expired sessions"""
        current_time = datetime.now()
        expired = []
        
        for session_id, data in self.sessions.items():
            if (current_time - data['last_accessed']).total_seconds() > (self.ttl_hours * 3600):
                expired.append(session_id)
        
        for session_id in expired:
            if session_id in self.sessions:
                del self.sessions[session_id]