import chromadb
from sentence_transformers import SentenceTransformer
from typing import Dict, List, Optional
from src.core.config import ProjectConfig
from src.temporal.temporal_engine import TemporalEngine
import torch

class VectorManager:
    """Simplified vector store management"""
    
    def __init__(self):
        self.config = ProjectConfig()
        
        # Debugging log for initialization
        print("Initializing VectorManager...")
        
        # Initialize SentenceTransformer model with proper device handling
        print("Loading SentenceTransformer model...")
        self.embedding_model = SentenceTransformer(self.config.EMBEDDING_MODEL)
        
        # Check if the model is on a meta device and handle it
        if self.embedding_model.device.type == 'meta':
            print("Model is on meta device. Moving to CPU...")
            self.embedding_model = self.embedding_model.to_empty(device='cpu')
        
        # Move model to the appropriate device
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.embedding_model.to(device)
        print(f"Model successfully loaded and moved to {device}.")
        
        # Initialize ChromaDB client
        print("Initializing ChromaDB client...")
        self.client = chromadb.PersistentClient(path=self.config.CHROMA_DB_PATH)
        self.collection = self.client.get_or_create_collection(
            name="financial_chunks",
            metadata={"description": "Financial document chunks"}
        )
        print("ChromaDB client initialized successfully.")
        
        # Initialize TemporalEngine
        print("Initializing TemporalEngine...")
        self.temporal_engine = TemporalEngine()
        print("TemporalEngine initialized successfully.")
    
    def add_document(self, chunks: List[Dict], doc_fingerprint: str, doc_name: str):
        """Add document chunks to vector store"""
        if not chunks:
            print("No chunks provided. Skipping document addition.")
            return
        
        print(f"Enhancing chunks with temporal context for document: {doc_name}...")
        enhanced_chunks = self.temporal_engine.enhance_chunks_with_temporal(chunks)
        
        documents = []
        metadatas = []
        ids = []
        embeddings = []
        
        for i, chunk in enumerate(enhanced_chunks):
            content = chunk['content']
            if not content.strip():
                print(f"Skipping empty chunk at index {i}.")
                continue
            
            # Generate embedding
            print(f"Generating embedding for chunk {i}...")
            embedding = self.embedding_model.encode(content)
            
            # Create metadata
            metadata = {
                "page": str(chunk.get('page', 'unknown')),
                "source_type": chunk.get('source_type', 'text'),
                "document_fingerprint": doc_fingerprint,
                "document_name": doc_name,
                "temporal_periods": str(chunk.get('temporal_periods', [])),
                "temporal_confidence": chunk.get('temporal_confidence', 0.0),
                "has_temporal_context": chunk.get('has_temporal_context', False)
            }
            
            chunk_id = f"{doc_fingerprint}_{i}"
            
            documents.append(content)
            metadatas.append(metadata)
            ids.append(chunk_id)
            embeddings.append(embedding.tolist())
        
        if documents:
            print(f"Adding {len(documents)} chunks to the vector store for document: {doc_name}...")
            self.collection.add(
                documents=documents,
                embeddings=embeddings,
                metadatas=metadatas,
                ids=ids
            )
            print(f"Successfully added {len(documents)} chunks for {doc_name}.")
        else:
            print("No valid chunks to add to the vector store.")
    
    def query(self, query_text: str, n_results: int = 5, 
              filters: Optional[Dict] = None) -> List[Dict]:
        """Query vector store with temporal awareness"""
        print(f"Processing query: {query_text}")
        
        # Extract temporal context from query
        query_entities = self.temporal_engine.extract_temporal_entities(query_text)
        query_periods = self.temporal_engine.standardize_periods(query_entities)
        print(f"Extracted temporal entities: {query_entities}")
        
        # Generate query embedding
        print("Generating query embedding...")
        query_embedding = self.embedding_model.encode(query_text)
        
        # Perform search
        print("Performing vector store query...")
        results = self.collection.query(
            query_embeddings=[query_embedding.tolist()],
            n_results=n_results,
            include=['documents', 'metadatas', 'distances'],
            where=filters
        )
        
        # Format results
        formatted_results = []
        if results['documents'] and results['documents'][0]:
            for i in range(len(results['documents'][0])):
                metadata = results['metadatas'][0][i]
                
                result = {
                    "content": results['documents'][0][i],
                    "metadata": {
                        "page": metadata.get('page', 'N/A'),
                        "source_type": metadata.get('source_type', 'text'),
                        "document_name": metadata.get('document_name', 'unknown'),
                        "document_fingerprint": metadata.get('document_fingerprint', 'unknown')
                    },
                    "similarity_score": 1 - results['distances'][0][i],
                    "temporal_periods": eval(metadata.get('temporal_periods', '[]')),
                    "temporal_confidence": metadata.get('temporal_confidence', 0.0)
                }
                
                # Apply temporal boost if relevant
                if query_periods and result['temporal_periods']:
                    temporal_boost = self._calculate_temporal_boost(
                        query_periods, result['temporal_periods']
                    )
                    result['final_score'] = min(result['similarity_score'] + temporal_boost, 1.0)
                else:
                    result['final_score'] = result['similarity_score']
                
                formatted_results.append(result)
        
        # Sort by final score
        formatted_results.sort(key=lambda x: x['final_score'], reverse=True)
        print(f"Query completed. Found {len(formatted_results)} results.")
        return formatted_results
    
    def _calculate_temporal_boost(self, query_periods: List[str], 
                                 chunk_periods: List[str]) -> float:
        """Calculate temporal relevance boost"""
        if not query_periods or not chunk_periods:
            return 0.0
        
        max_similarity = 0.0
        for q_period in query_periods:
            for c_period in chunk_periods:
                similarity = self.temporal_engine.calculate_temporal_similarity(q_period, c_period)
                max_similarity = max(max_similarity, similarity)
        
        return max_similarity * 0.2  # 20% boost for temporal relevance