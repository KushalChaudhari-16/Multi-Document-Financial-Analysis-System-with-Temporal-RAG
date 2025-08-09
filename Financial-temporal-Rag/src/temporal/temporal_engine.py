import re
from datetime import datetime
from typing import Dict, List
from collections import defaultdict
from src.core.config import ProjectConfig
from src.core.utils import Utils

class TemporalEngine:
    """Simplified temporal intelligence engine"""
    
    def __init__(self):
        self.config = ProjectConfig()
    
    def extract_temporal_entities(self, text: str) -> Dict:
        """Extract temporal information from text"""
        text_lower = text.lower()
        
        entities = {
            'quarters': [],
            'years': [],
            'relative_terms': [],
            'confidence': 0.0
        }
        
        # Extract quarters
        for quarter in self.config.QUARTERS:
            if quarter in text_lower:
                entities['quarters'].append(quarter.upper())
        
        # Extract years
        for year in self.config.YEARS:
            if str(year) in text:
                entities['years'].append(year)
        
        # Extract relative terms
        relative_terms = ['previous', 'prior', 'last', 'current', 'next', 'yoy', 'qoq']
        for term in relative_terms:
            if term in text_lower:
                entities['relative_terms'].append(term)
        
        # Calculate confidence
        entities['confidence'] = self._calculate_temporal_confidence(entities)
        
        return entities
    
    def standardize_periods(self, entities: Dict) -> List[str]:
        """Convert temporal entities to standard period format"""
        periods = []
        
        quarters = entities.get('quarters', [])
        years = entities.get('years', [])
        
        if quarters and years:
            for quarter in quarters:
                for year in years:
                    periods.append(f"{quarter.upper()}_{year}")
        elif years:
            for year in years:
                periods.append(f"FY_{year}")
        
        return list(set(periods))
    
    def enhance_chunks_with_temporal(self, chunks: List[Dict]) -> List[Dict]:
        """Add temporal context to chunks"""
        enhanced_chunks = []
        
        for chunk in chunks:
            content = chunk.get('content', '')
            entities = self.extract_temporal_entities(content)
            periods = self.standardize_periods(entities)
            
            enhanced_chunk = chunk.copy()
            enhanced_chunk.update({
                'temporal_entities': entities,
                'temporal_periods': periods,
                'temporal_confidence': entities['confidence'],
                'has_temporal_context': len(periods) > 0
            })
            
            enhanced_chunks.append(enhanced_chunk)
        
        return enhanced_chunks
    
    def calculate_temporal_similarity(self, period1: str, period2: str) -> float:
        """Calculate similarity between temporal periods"""
        if period1 == period2:
            return 1.0
        
        # Parse periods
        p1_parts = period1.split('_')
        p2_parts = period2.split('_')
        
        if len(p1_parts) != 2 or len(p2_parts) != 2:
            return 0.0
        
        # Compare years
        try:
            year1, year2 = int(p1_parts[1]), int(p2_parts[1])
            year_diff = abs(year1 - year2)
            
            if year_diff == 0:
                return 0.8 if p1_parts[0] != p2_parts[0] else 1.0
            elif year_diff == 1:
                return 0.6
            else:
                return 0.2
        except:
            return 0.0
    
    def _calculate_temporal_confidence(self, entities: Dict) -> float:
        """Calculate confidence score for temporal extraction"""
        score = 0.0
        if entities['quarters']:
            score += 0.4
        if entities['years']:
            score += 0.4
        if entities['relative_terms']:
            score += 0.2
        return min(score, 1.0)