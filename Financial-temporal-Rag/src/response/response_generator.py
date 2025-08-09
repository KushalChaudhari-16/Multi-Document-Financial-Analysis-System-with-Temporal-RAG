import google.generativeai as genai
from typing import Dict, List, Optional

class ResponseGenerator:
    """Simplified response generation with causal awareness"""
    
    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-2.0-flash')
    
    def generate_response(self, query: str, results: List[Dict], 
                         session_context: Optional[Dict] = None) -> Dict:
        """Generate structured response"""
        
        if not results:
            return {
                'response': "No relevant information found.",
                'confidence_score': 0.0,
                'sources_used': 0
            }
        
        # Build context
        context = self._build_context(query, results, session_context)
        
        try:
            response = self.model.generate_content(context)
            ai_response = response.text
            
            confidence = self._calculate_confidence(results, ai_response)
            
            return {
                'response': ai_response,
                'confidence_score': confidence,
                'sources_used': len(results),
                'causal_insights': self._extract_simple_causals(results)
            }
            
        except Exception as e:
            return {
                'response': f"Error generating response: {str(e)}",
                'confidence_score': 0.0,
                'sources_used': len(results)
            }
    
    def _build_context(self, query: str, results: List[Dict], 
                      session_context: Optional[Dict] = None) -> str:
        """Build context for LLM"""
        
        context_parts = [
            "You are a financial analyst. Provide clear, accurate answers based on the sources.",
            f"Query: {query}",
            "",
            "SOURCES:"
        ]
        
        for i, result in enumerate(results[:5], 1):
            metadata = result['metadata']
            temporal_info = ""
            if result.get('temporal_periods'):
                temporal_info = f" [Periods: {', '.join(result['temporal_periods'])}]"
            
            context_parts.extend([
                f"Source {i}: {metadata['document_name']} (Page {metadata['page']}){temporal_info}",
                f"Content: {result['content'][:400]}...",
                ""
            ])
        
        if session_context and session_context.get('themes'):
            context_parts.extend([
                f"Session themes: {', '.join(session_context['themes'])}",
                ""
            ])
        
        context_parts.extend([
            "REQUIREMENTS:",
            "1. Answer the query directly using the sources",
            "2. Explain causal relationships when relevant (WHY things happened)",
            "3. Reference specific sources and time periods",
            "4. Provide actionable insights where possible",
            "",
            "Response:"
        ])
        
        return "\n".join(context_parts)
    
    def _calculate_confidence(self, results: List[Dict], response: str) -> float:
        """Calculate response confidence"""
        if not results:
            return 0.0
        
        # Base confidence from similarity scores
        similarities = [r.get('final_score', r.get('similarity_score', 0)) for r in results]
        base_confidence = sum(similarities) / len(similarities)
        
        # Boost for temporal context
        temporal_boost = 0.0
        temporal_chunks = sum(1 for r in results if r.get('temporal_periods'))
        if temporal_chunks > 0:
            temporal_boost = min(temporal_chunks / len(results) * 0.1, 0.1)
        
        # Boost for response length (longer = more detailed)
        length_boost = min(len(response) / 1000 * 0.05, 0.05)
        
        total_confidence = base_confidence + temporal_boost + length_boost
        return min(max(total_confidence, 0.0), 1.0)
    
    def _extract_simple_causals(self, results: List[Dict]) -> List[str]:
        """Extract simple causal patterns from results"""
        causal_patterns = []
        
        causal_keywords = [
            "due to", "because of", "resulted in", "led to", "caused by",
            "as a result", "consequently", "therefore", "thus"
        ]
        
        for result in results:
            content = result['content'].lower()
            for keyword in causal_keywords:
                if keyword in content:
                    # Extract sentence containing causal keyword
                    sentences = content.split('.')
                    for sentence in sentences:
                        if keyword in sentence:
                            causal_patterns.append(sentence.strip())
                            break
        
        return causal_patterns[:3]  # Return top 3
