"""
Configuration module for AI Test Case Generator
Handles environment variables and system settings
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Configuration class"""
    
    # API Configuration
    GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")
    
    # Vector DB Configuration
    CHROMA_DB_PATH = os.getenv("CHROMA_DB_PATH", "./vector_db")
    CHROMA_COLLECTION_NAME = "test_case_memory"
    CHROMA_EMBEDDING_MODEL = "all-MiniLM-L6-v2"
    
    # LLM Configuration
    LLM_MODEL = "gemini-pro"
    LLM_TEMPERATURE = 0.7
    LLM_MAX_TOKENS = 2048
    
    # Workflow Configuration
    MAX_ITERATIONS = 5
    MEMORY_RETRIEVAL_LIMIT = 5
    SIMILARITY_THRESHOLD = 0.7
    
    # Logging Configuration
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE = "test_case_generator.log"
    
    # Project paths
    PROJECT_ROOT = Path(__file__).parent.parent.parent
    TESTS_DIR = PROJECT_ROOT / "tests"
    DATA_DIR = PROJECT_ROOT / "data"
    
    @classmethod
    def validate(cls):
        """Validate critical configuration"""
        if not cls.GOOGLE_API_KEY:
            raise ValueError("GOOGLE_API_KEY environment variable not set")
        return True
