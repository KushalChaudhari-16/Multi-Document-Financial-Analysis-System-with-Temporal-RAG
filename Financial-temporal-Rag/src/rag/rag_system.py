from typing import Dict, List, Optional
from src.vector.vector_manager import VectorManager
from src.memory.session_manager import SessionManager
from src.response.response_generator import ResponseGenerator
from src.multi_document.document_registry import DocumentRegistry
from src.temporal.temporal_engine import TemporalEngine

class RAGSystem:
    """Main RAG system orchestrating all components"""
    
    def __init__(self, api_key: str):
        self.vector_manager = VectorManager()
        self.session_manager = SessionManager()
        self.response_generator = ResponseGenerator(api_key)
        self.document_registry = DocumentRegistry()
        self.temporal_engine = TemporalEngine()
        
        print("RAG System initialized successfully")
    
    def add_document(self, pdf_path: str, chunks: List[Dict], 
                    doc_name: Optional[str] = None) -> str:
        """Add document to the system"""
        
        # Register document
        fingerprint = self.document_registry.register_document(pdf_path, chunks, doc_name)
        
        # Add to vector store
        self.vector_manager.add_document(chunks, fingerprint, doc_name or "Unknown")
        
        print(f"Document added: {doc_name or pdf_path} ({fingerprint})")
        return fingerprint
    
    def query_with_memory(self, query: str, session_id: Optional[str] = None,
                         n_results: int = 5) -> Dict:
        """Query with session memory"""
        
        # Create or get session
        if not session_id:
            session_id = self.session_manager.create_session()
        elif not self.session_manager.get_session(session_id):
            session_id = self.session_manager.create_session(session_id)
        
        # Get session context
        session_context = self.session_manager.get_context(session_id)
        
        # Enhance query with memory
        enhanced_query = self._enhance_query_with_memory(query, session_context)
        
        # Search vector store
        results = self.vector_manager.query(enhanced_query, n_results)
        
        # Apply memory boost
        boosted_results = self._apply_memory_boost(results, session_context)
        
        # Generate response
        response = self.response_generator.generate_response(
            query, boosted_results, session_context
        )
        
        # Update session
        self.session_manager.add_query(session_id, query, boosted_results)
        
        return {
            'session_id': session_id,
            'query': query,
            'enhanced_query': enhanced_query,
            'results': boosted_results,
            'response': response['response'],
            'confidence_score': response['confidence_score'],
            'sources_used': response['sources_used'],
            'session_context': session_context,
            'causal_insights': response.get('causal_insights', [])
        }
    
    def cross_document_analysis(self, query: str, document_fingerprints: List[str]) -> Dict:
        """Perform cross-document analysis"""
        
        # Get cross-document relationships
        cross_analysis = self.document_registry.get_cross_document_analysis(document_fingerprints)
        
        # Query across documents
        all_results = []
        for fingerprint in document_fingerprints:
            doc_results = self.vector_manager.query(
                query, 
                n_results=3, 
                filters={"document_fingerprint": fingerprint}
            )
            all_results.extend(doc_results)
        
        # Sort by score
        all_results.sort(key=lambda x: x['final_score'], reverse=True)
        
        # Generate response
        response = self.response_generator.generate_response(query, all_results[:10])
        
        return {
            'query': query,
            'documents_analyzed': len(document_fingerprints),
            'cross_document_insights': cross_analysis,
            'results': all_results[:10],
            'response': response['response'],
            'confidence_score': response['confidence_score']
        }
    
    def temporal_trend_analysis(self, query: str, target_periods: List[str] = None) -> Dict:
        """Analyze trends across time periods"""
        
        # Extract temporal context from query
        query_entities = self.temporal_engine.extract_temporal_entities(query)
        periods = target_periods or self.temporal_engine.standardize_periods(query_entities)
        
        if not periods:
            # Default to recent periods
            periods = ['Q1_2023', 'Q2_2023', 'Q3_2023', 'Q4_2023', 'Q1_2024', 'Q2_2024']
        
        # Query for each period
        period_results = {}
        all_results = []
        
        for period in periods:
            # Search for chunks matching this period
            results = []
            general_results = self.vector_manager.query(query, n_results=10)
            
            for result in general_results:
                if period in result.get('temporal_periods', []):
                    results.append(result)
            
            if results:
                period_results[period] = {
                    'results_count': len(results),
                    'avg_confidence': sum(r['temporal_confidence'] for r in results) / len(results),
                    'results': results[:3]
                }
                all_results.extend(results[:3])
        
        # Generate trend analysis response
        response = self.response_generator.generate_response(query, all_results)
        
        return {
            'query': query,
            'periods_analyzed': list(period_results.keys()),
            'period_results': period_results,
            'trend_insights': self._generate_trend_insights(period_results),
            'response': response['response'],
            'confidence_score': response['confidence_score']
        }
    
    def _enhance_query_with_memory(self, query: str, session_context: Dict) -> str:
        """Enhance query with session memory"""
        enhanced_query = query
        
        if session_context.get('focused_documents'):
            docs = ', '.join(session_context['focused_documents'][:2])
            enhanced_query += f" focusing on {docs}"
        
        if session_context.get('temporal_focus'):
            top_period = list(session_context['temporal_focus'].keys())[0]
            enhanced_query += f" particularly for {top_period}"
        
        return enhanced_query
    
    def _apply_memory_boost(self, results: List[Dict], session_context: Dict) -> List[Dict]:
        """Apply memory-based relevance boost"""
        focused_docs = set(session_context.get('focused_documents', []))
        
        for result in results:
            doc_name = result['metadata']['document_name']
            if doc_name in focused_docs:
                result['final_score'] = min(result['final_score'] + 0.1, 1.0)
        
        results.sort(key=lambda x: x['final_score'], reverse=True)
        return results
    
    def _generate_trend_insights(self, period_results: Dict) -> List[str]:
        """Generate insights from trend analysis"""
        insights = []
        
        if len(period_results) > 1:
            periods = sorted(period_results.keys())
            insights.append(f"Analysis spans {len(periods)} periods from {periods[0]} to {periods[-1]}")
            
            # Compare first and last period confidence
            first_conf = period_results[periods[0]]['avg_confidence']
            last_conf = period_results[periods[-1]]['avg_confidence']
            
            if last_conf > first_conf * 1.1:
                insights.append("Information quality and specificity improved over time")
            elif last_conf < first_conf * 0.9:
                insights.append("Information became less specific in recent periods")
        
        return insights
    
    def get_session_summary(self, session_id: str) -> Dict:
        """Get session summary"""
        session_context = self.session_manager.get_context(session_id)
        
        if not session_context:
            return {}
        
        return {
            'session_id': session_id,
            'duration_hours': session_context['session_duration'],
            'total_queries': session_context['total_queries'],
            'focused_documents': session_context['focused_documents'],
            'temporal_focus': session_context['temporal_focus'],
            'themes': session_context['themes'],
            'recent_queries': session_context['recent_queries']
        }