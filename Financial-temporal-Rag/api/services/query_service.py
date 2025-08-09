from typing import List, Optional, Dict
from src.rag.rag_system import RAGSystem
from api.utils.exceptions import QueryProcessingError
from api.models.requests import QueryType
from api.models.responses import SearchResult, QueryResponse

class QueryService:
    """Service for query operations"""
    
    def __init__(self, rag_system: RAGSystem):
        self.rag_system = rag_system
    
    def process_query(
        self,
        query: str,
        query_type: QueryType,
        session_id: Optional[str] = None,
        n_results: int = 5,
        document_fingerprints: Optional[List[str]] = None,
        target_periods: Optional[List[str]] = None
    ) -> Dict:
        """Process query based on type"""
        
        try:
            if query_type == QueryType.REGULAR:
                return self._process_regular_query(query, session_id, n_results)
            
            elif query_type == QueryType.CROSS_DOCUMENT:
                if not document_fingerprints:
                    # Use all documents if none specified
                    docs = self.rag_system.document_registry.list_documents()
                    document_fingerprints = [doc['fingerprint'] for doc in docs]
                
                return self._process_cross_document_query(query, document_fingerprints)
            
            elif query_type == QueryType.TEMPORAL_TREND:
                return self._process_temporal_trend_query(query, target_periods)
            
            else:
                raise QueryProcessingError(f"Unsupported query type: {query_type}")
                
        except Exception as e:
            raise QueryProcessingError(f"Query processing failed: {str(e)}")
    
    def _process_regular_query(self, query: str, session_id: Optional[str], n_results: int) -> Dict:
        """Process regular query with memory"""
        result = self.rag_system.query_with_memory(query, session_id, n_results)
        
        # Convert results to SearchResult models
        search_results = [
            SearchResult(
                content=r['content'],
                metadata=r['metadata'],
                similarity_score=r['similarity_score'],
                final_score=r['final_score'],
                temporal_periods=r.get('temporal_periods', []),
                temporal_confidence=r.get('temporal_confidence', 0.0)
            )
            for r in result['results']
        ]
        
        return {
            'session_id': result['session_id'],
            'query': result['query'],
            'enhanced_query': result.get('enhanced_query'),
            'query_type': 'regular',
            'results': search_results,
            'response': result['response'],
            'confidence_score': result['confidence_score'],
            'sources_used': result['sources_used'],
            'session_context': result.get('session_context'),
            'causal_insights': result.get('causal_insights', [])
        }
    
    def _process_cross_document_query(self, query: str, document_fingerprints: List[str]) -> Dict:
        """Process cross-document analysis query"""
        result = self.rag_system.cross_document_analysis(query, document_fingerprints)
        
        search_results = [
            SearchResult(
                content=r['content'],
                metadata=r['metadata'],
                similarity_score=r['similarity_score'],
                final_score=r['final_score'],
                temporal_periods=r.get('temporal_periods', []),
                temporal_confidence=r.get('temporal_confidence', 0.0)
            )
            for r in result['results']
        ]
        
        return {
            'query': result['query'],
            'documents_analyzed': result['documents_analyzed'],
            'cross_document_insights': result['cross_document_insights'],
            'results': search_results,
            'response': result['response'],
            'confidence_score': result['confidence_score']
        }
    
    def _process_temporal_trend_query(self, query: str, target_periods: Optional[List[str]]) -> Dict:
        """Process temporal trend analysis query"""
        result = self.rag_system.temporal_trend_analysis(query, target_periods)
        
        # Convert nested results to SearchResult models
        all_results = []
        for period, period_data in result.get('period_results', {}).items():
            for r in period_data.get('results', []):
                all_results.append(SearchResult(
                    content=r['content'],
                    metadata=r['metadata'],
                    similarity_score=r['similarity_score'],
                    final_score=r['final_score'],
                    temporal_periods=r.get('temporal_periods', []),
                    temporal_confidence=r.get('temporal_confidence', 0.0)
                ))
        
        return {
            'query': result['query'],
            'periods_analyzed': result['periods_analyzed'],
            'period_results': result['period_results'],
            'trend_insights': result.get('trend_insights', []),
            'response': result['response'],
            'confidence_score': result['confidence_score'],
            'results': all_results[:10]  # Limit results for API response
        }
