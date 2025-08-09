import os
from dataclasses import dataclass
from typing import Dict, List


@dataclass
class ProjectConfig:
    # Model configurations
    EMBEDDING_MODEL = 'all-MiniLM-L6-v2'
    LLM_MODEL = 'gemini-2.0-flash'
    
    # Database paths
    CHROMA_DB_PATH = './chroma_db'
    METADATA_PATH = './documents_metadata.json'
    
    # Processing limits
    MAX_CHUNKS_PER_DOC = 1000
    MAX_SESSIONS = 10
    SESSION_TTL_HOURS = 24
    
    # Temporal patterns (simplified)
    QUARTERS = ['q1', 'q2', 'q3', 'q4', 'first quarter', 'second quarter']
    YEARS = list(range(2020, 2026))
    FINANCIAL_TERMS = ['npa', 'npl', 'roe', 'roa', 'cet1', 'tier1', 'nim']
    
    @classmethod
    def get_api_key(cls) -> str:
        from dotenv import load_dotenv
        load_dotenv()
        return os.getenv("GEMINI_API_KEY")
