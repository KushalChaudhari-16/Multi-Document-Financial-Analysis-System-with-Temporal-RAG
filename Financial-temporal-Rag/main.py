import os
import glob
import sys
import traceback
from typing import List

# Add debug prints to see what's happening
print("Script started successfully")
print(f"Current working directory: {os.getcwd()}")
print(f"Python path: {sys.path}")

try:
    from src.core.config import ProjectConfig
    print("✓ ProjectConfig imported successfully")
except ImportError as e:
    print(f"✗ Failed to import ProjectConfig: {e}")
    sys.exit(1)

try:
    from src.processing.pdf_extractor import PDFExtractor
    print("✓ PDFExtractor imported successfully")
except ImportError as e:
    print(f"✗ Failed to import PDFExtractor: {e}")
    sys.exit(1)

try:
    from src.processing.document_processor import DocumentProcessor
    print("✓ DocumentProcessor imported successfully")
except ImportError as e:
    print(f"✗ Failed to import DocumentProcessor: {e}")
    sys.exit(1)

try:
    from src.rag.rag_system import RAGSystem
    print("✓ RAGSystem imported successfully")
except ImportError as e:
    print(f"✗ Failed to import RAGSystem: {e}")
    sys.exit(1)

class FinancialRAGApp:
    """Main application orchestrating the entire workflow"""
    
    def __init__(self, data_dir: str):
        print(f"Initializing FinancialRAGApp with data_dir: {data_dir}")
        self.data_dir = data_dir
        
        try:
            self.config = ProjectConfig()
            print("✓ ProjectConfig initialized")
        except Exception as e:
            print(f"✗ Failed to initialize ProjectConfig: {e}")
            raise
        
        # Initialize components
        try:
            self.pdf_extractor = PDFExtractor()
            print("✓ PDFExtractor initialized")
        except Exception as e:
            print(f"✗ Failed to initialize PDFExtractor: {e}")
            raise
            
        try:
            self.document_processor = DocumentProcessor()
            print("✓ DocumentProcessor initialized")
        except Exception as e:
            print(f"✗ Failed to initialize DocumentProcessor: {e}")
            raise
        
        # Get API key
        try:
            api_key = self.config.get_api_key()
            if not api_key:
                raise ValueError("GEMINI_API_KEY not found in environment variables")
            print("✓ API key retrieved successfully")
        except Exception as e:
            print(f"✗ Failed to get API key: {e}")
            raise
        
        try:
            self.rag_system = RAGSystem(api_key)
            print("✓ RAGSystem initialized")
        except Exception as e:
            print(f"✗ Failed to initialize RAGSystem: {e}")
            raise
        
        print("Financial RAG Application initialized successfully")
    
    def process_documents(self, force_reprocess: bool = False) -> List[str]:
        """Process all PDF documents in data directory"""
        
        print(f"Looking for PDF files in: {self.data_dir}")
        
        # Find PDF files
        pdf_files = glob.glob(os.path.join(self.data_dir, "*.pdf"))
        
        if not pdf_files:
            print(f"No PDF files found in {self.data_dir}")
            # List what files are actually in the directory
            try:
                all_files = os.listdir(self.data_dir)
                print(f"Files in directory: {all_files}")
            except Exception as e:
                print(f"Could not list directory contents: {e}")
            return []
        
        print(f"Found {len(pdf_files)} PDF files: {pdf_files}")
        
        processed_fingerprints = []
        
        for pdf_path in pdf_files:
            try:
                print(f"\nProcessing: {os.path.basename(pdf_path)}")
                
                # Extract content
                extracted_content = self.pdf_extractor.extract_content(pdf_path)
                
                # Process into chunks
                chunks = self.document_processor.process_document(extracted_content)
                
                if not chunks:
                    print(f"No chunks created for {pdf_path}")
                    continue
                
                # Add to RAG system
                doc_name = os.path.splitext(os.path.basename(pdf_path))[0]
                fingerprint = self.rag_system.add_document(pdf_path, chunks, doc_name)
                
                processed_fingerprints.append(fingerprint)
                print(f"Successfully processed: {doc_name} ({len(chunks)} chunks)")
                
            except Exception as e:
                print(f"Error processing {pdf_path}: {e}")
                traceback.print_exc()
                continue
        
        print(f"\nProcessing complete: {len(processed_fingerprints)} documents successfully processed")
        return processed_fingerprints
    
    def interactive_session(self):
        """Start interactive query session"""
        
        print("\n" + "="*60)
        print("FINANCIAL RAG SYSTEM - INTERACTIVE SESSION")
        print("="*60)
        print("Commands:")
        print("  ask <question>     - Regular query with memory")
        print("  cross <question>   - Cross-document analysis")  
        print("  trend <question>   - Temporal trend analysis")
        print("  session            - Show session summary")
        print("  docs               - List documents")
        print("  quit               - Exit")
        print("="*60)
        
        session_id = self.rag_system.session_manager.create_session()
        print(f"Session ID: {session_id}")
        
        while True:
            try:
                user_input = input(f"\n[Query] Enter command: ").strip()
                
                if user_input.lower() in ['quit', 'exit', 'q']:
                    print("Session ended. Goodbye!")
                    break
                
                if not user_input:
                    continue
                
                if user_input.startswith('ask '):
                    query = user_input[4:].strip()
                    self._handle_regular_query(query, session_id)
                
                elif user_input.startswith('cross '):
                    query = user_input[6:].strip()
                    self._handle_cross_document_query(query)
                
                elif user_input.startswith('trend '):
                    query = user_input[6:].strip()
                    self._handle_trend_analysis(query)
                
                elif user_input == 'session':
                    self._show_session_summary(session_id)
                
                elif user_input == 'docs':
                    self._list_documents()
                
                else:
                    # Default to regular query
                    self._handle_regular_query(user_input, session_id)
                
            except KeyboardInterrupt:
                print("\nSession ended. Goodbye!")
                break
            except Exception as e:
                print(f"Error: {e}")
                traceback.print_exc()
    
    def _handle_regular_query(self, query: str, session_id: str):
        """Handle regular query with memory"""
        result = self.rag_system.query_with_memory(query, session_id)
        
        print(f"\nQuery: {query}")
        print(f"Enhanced: {result['enhanced_query']}")
        print(f"\nFound {len(result['results'])} sources:")
        
        for i, res in enumerate(result['results'][:3], 1):
            print(f"  {i}. {res['metadata']['document_name']} (Page {res['metadata']['page']}) - Score: {res['final_score']:.3f}")
        
        print(f"\n--- RESPONSE ---")
        print(result['response'])
        print(f"\nConfidence: {result['confidence_score']:.3f}")
        
        if result.get('causal_insights'):
            print(f"\nCausal Insights:")
            for insight in result['causal_insights'][:2]:
                print(f"  • {insight}")
    
    def _handle_cross_document_query(self, query: str):
        """Handle cross-document analysis"""
        # Get all document fingerprints
        docs = self.rag_system.document_registry.list_documents()
        fingerprints = [doc['fingerprint'] for doc in docs]
        
        if len(fingerprints) < 2:
            print("Need at least 2 documents for cross-document analysis")
            return
        
        result = self.rag_system.cross_document_analysis(query, fingerprints)
        
        print(f"\nCross-Document Analysis: {query}")
        print(f"Documents analyzed: {result['documents_analyzed']}")
        
        insights = result['cross_document_insights']
        if insights.get('common_entities'):
            print(f"Common entities found across documents:")
            for entity_type, entities in insights['common_entities'].items():
                if entities:
                    print(f"  {entity_type}: {', '.join(entities.keys())}")
        
        print(f"\n--- ANALYSIS ---")
        print(result['response'])
        print(f"\nConfidence: {result['confidence_score']:.3f}")
    
    def _handle_trend_analysis(self, query: str):
        """Handle temporal trend analysis"""
        result = self.rag_system.temporal_trend_analysis(query)
        
        print(f"\nTrend Analysis: {query}")
        print(f"Periods analyzed: {', '.join(result['periods_analyzed'])}")
        
        if result.get('trend_insights'):
            print(f"\nTrend Insights:")
            for insight in result['trend_insights']:
                print(f"  • {insight}")
        
        print(f"\n--- ANALYSIS ---")
        print(result['response'])
        print(f"\nConfidence: {result['confidence_score']:.3f}")
    
    def _show_session_summary(self, session_id: str):
        """Show session summary"""
        summary = self.rag_system.get_session_summary(session_id)
        
        if summary:
            print(f"\n--- SESSION SUMMARY ---")
            print(f"Duration: {summary['duration_hours']:.1f} hours")
            print(f"Total queries: {summary['total_queries']}")
            print(f"Documents focus: {', '.join(summary['focused_documents'][:3])}")
            print(f"Themes: {', '.join(summary['themes'])}")
        else:
            print("No session data available")
    
    def _list_documents(self):
        """List all registered documents"""
        docs = self.rag_system.document_registry.list_documents()
        
        print(f"\n--- REGISTERED DOCUMENTS ---")
        for i, doc in enumerate(docs, 1):
            print(f"{i}. {doc['document_name']} ({doc['document_type']}) - {doc['total_chunks']} chunks")

def main():
    """Main entry point"""
    
    print("Starting main function...")
    
    # Configuration
    project_root = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(project_root, "data")  # Fixed: removed os.path.dirname()
    
    print(f"Project root: {project_root}")
    print(f"Data directory: {data_dir}")
    
    # Validate data directory
    if not os.path.exists(data_dir):
        print(f"Data directory not found: {data_dir}")
        print("Please create the directory and add your PDF files")
        
        # Try to create the data directory
        try:
            os.makedirs(data_dir, exist_ok=True)
            print(f"Created data directory: {data_dir}")
        except Exception as e:
            print(f"Could not create data directory: {e}")
            return
    else:
        print(f"✓ Data directory exists: {data_dir}")
    
    try:
        # Initialize application
        print("Initializing application...")
        app = FinancialRAGApp(data_dir)
        
        # Process documents
        print("Processing documents...")
        processed = app.process_documents()
        
        if not processed:
            print("No documents were processed successfully")
            print("Make sure you have PDF files in the data directory")
            return
        
        # Start interactive session
        app.interactive_session()
        
    except Exception as e:
        print(f"Application error: {e}")
        traceback.print_exc()

if __name__ == "__main__":
    print("Script is being run directly")
    main()
    print("Script execution completed")
else:
    print(f"Script imported as module: {__name__}")