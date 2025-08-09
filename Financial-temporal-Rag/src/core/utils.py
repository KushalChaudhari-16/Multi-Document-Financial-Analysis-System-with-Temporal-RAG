import hashlib
import json
import re
from datetime import datetime
from typing import Dict, List, Any

class Utils:
    @staticmethod
    def generate_fingerprint(content: str, metadata: Dict = None) -> str:
        """Generate unique fingerprint for content"""
        data = f"{content}_{metadata or ''}"
        return hashlib.md5(data.encode()).hexdigest()[:16]
    
    @staticmethod
    def extract_entities(text: str, patterns: Dict[str, List[str]]) -> Dict[str, List[str]]:
        """Extract entities using regex patterns"""
        entities = {}
        text_lower = text.lower()
        
        for entity_type, pattern_list in patterns.items():
            found = []
            for pattern in pattern_list:
                if pattern in text_lower:
                    found.append(pattern)
            entities[entity_type] = list(set(found))
        
        return entities
    
    @staticmethod
    def calculate_similarity(list1: List, list2: List) -> float:
        """Calculate Jaccard similarity between two lists"""
        set1, set2 = set(list1), set(list2)
        if not set1 and not set2:
            return 1.0
        intersection = len(set1.intersection(set2))
        union = len(set1.union(set2))
        return intersection / union if union > 0 else 0.0
    
    @staticmethod
    def safe_json_loads(json_str: str, default=None):
        """Safely load JSON with fallback"""
        try:
            return json.loads(json_str)
        except:
            return default or []    