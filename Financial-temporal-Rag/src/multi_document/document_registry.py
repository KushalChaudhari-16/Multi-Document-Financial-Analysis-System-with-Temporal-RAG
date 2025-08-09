import json
import os
from datetime import datetime
from typing import Dict, List, Optional
from src.core.utils import Utils
from src.core.config import ProjectConfig

class DocumentRegistry:
    """Simplified document management and relationship tracking"""
    
    def __init__(self, metadata_path: Optional[str] = None):
        self.metadata_path = metadata_path or ProjectConfig().METADATA_PATH
        self.registry = self._load_registry()
    
    def _load_registry(self) -> Dict:
        """Load document registry"""
        if os.path.exists(self.metadata_path):
            try:
                with open(self.metadata_path, 'r') as f:
                    return json.load(f)
            except:
                return {}
        return {}
    
    def _save_registry(self):
        """Save document registry"""
        try:
            with open(self.metadata_path, 'w') as f:
                json.dump(self.registry, f, indent=2)
        except Exception as e:
            print(f"Error saving registry: {e}")
    
    def register_document(self, pdf_path: str, chunks: List[Dict], 
                         doc_name: Optional[str] = None) -> str:
        """Register document and extract metadata"""
        
        # Generate fingerprint
        content_sample = " ".join([c.get('content', '')[:100] for c in chunks[:5]])
        fingerprint = Utils.generate_fingerprint(content_sample, {"path": pdf_path})
        
        if fingerprint in self.registry:
            return fingerprint
        
        # Extract entities
        all_text = " ".join([c.get('content', '') for c in chunks])
        
        entity_patterns = {
            'banks': ['jpmorgan', 'bank of america', 'wells fargo', 'citigroup'],
            'periods': ['q1', 'q2', 'q3', 'q4', '2023', '2024', '2025'],
            'metrics': ProjectConfig().FINANCIAL_TERMS
        }
        
        entities = Utils.extract_entities(all_text, entity_patterns)
        
        # Determine document type
        doc_type = 'unknown'
        if any(term in all_text.lower() for term in ['earnings', 'quarter']):
            doc_type = 'earnings_report'
        elif any(term in all_text.lower() for term in ['regulation', 'basel']):
            doc_type = 'regulatory_document'
        
        # Create registry entry
        self.registry[fingerprint] = {
            'fingerprint': fingerprint,
            'file_path': pdf_path,
            'document_name': doc_name or os.path.splitext(os.path.basename(pdf_path))[0],
            'document_type': doc_type,
            'registration_date': datetime.now().isoformat(),
            'total_chunks': len(chunks),
            'entities': entities
        }
        
        self._save_registry()
        return fingerprint
    
    def find_similar_documents(self, target_fingerprint: str, 
                              threshold: float = 0.3) -> List[Dict]:
        """Find similar documents"""
        if target_fingerprint not in self.registry:
            return []
        
        target_doc = self.registry[target_fingerprint]
        target_entities = target_doc['entities']
        
        similar_docs = []
        
        for fp, doc in self.registry.items():
            if fp == target_fingerprint:
                continue
            
            similarity = 0.0
            for entity_type in ['banks', 'periods', 'metrics']:
                similarity += Utils.calculate_similarity(
                    target_entities.get(entity_type, []),
                    doc['entities'].get(entity_type, [])
                ) * 0.33
            
            if similarity >= threshold:
                similar_docs.append({
                    'fingerprint': fp,
                    'document_name': doc['document_name'],
                    'similarity_score': similarity,
                    'document_type': doc['document_type']
                })
        
        return sorted(similar_docs, key=lambda x: x['similarity_score'], reverse=True)
    
    def get_cross_document_analysis(self, fingerprints: List[str]) -> Dict:
        """Analyze relationships between documents"""
        if len(fingerprints) < 2:
            return {"error": "Need at least 2 documents"}
        
        docs = [self.registry[fp] for fp in fingerprints if fp in self.registry]
        if not docs:
            return {"error": "No valid documents found"}
        
        # Collect common entities
        common_entities = {}
        for entity_type in ['banks', 'periods', 'metrics']:
            all_entities = []
            for doc in docs:
                all_entities.extend(doc['entities'].get(entity_type, []))
            
            # Count occurrences
            entity_counts = {}
            for entity in all_entities:
                entity_counts[entity] = entity_counts.get(entity, 0) + 1
            
            # Keep entities appearing in multiple docs
            common_entities[entity_type] = {
                entity: count for entity, count in entity_counts.items() if count > 1
            }
        
        return {
            'documents_analyzed': len(docs),
            'document_types': list(set(doc['document_type'] for doc in docs)),
            'common_entities': common_entities,
            'temporal_coverage': list(set(
                entity for doc in docs for entity in doc['entities'].get('periods', [])
            )),
            'bank_coverage': list(set(
                entity for doc in docs for entity in doc['entities'].get('banks', [])
            ))
        }
    
    def list_documents(self) -> List[Dict]:
        """List all registered documents"""
        return [
            {
                'fingerprint': fp,
                'document_name': data['document_name'],
                'document_type': data['document_type'],
                'total_chunks': data['total_chunks'],
                'registration_date': data['registration_date']
            }
            for fp, data in self.registry.items()
        ]