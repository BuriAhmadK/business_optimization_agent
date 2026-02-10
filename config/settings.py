"""Configuration management for the optimization copilot."""

import os
from pathlib import Path
from typing import Dict, Any
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Settings:
    """Application settings loaded from environment variables."""
    
    # API Configuration
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-1.5-pro")
    DEFAULT_TEMPERATURE: float = float(os.getenv("DEFAULT_TEMPERATURE", "0.0"))
    MAX_TOKENS: int = int(os.getenv("MAX_TOKENS", "8000"))
    
    # Project Configuration
    PROJECT_NAME: str = os.getenv("PROJECT_NAME", "optimization-copilot")
    WORKSPACE_DIR: Path = Path(os.getenv("WORKSPACE_DIR", "workspace"))
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    
    # RAG Configuration
    VECTOR_DB_PATH: Path = Path(os.getenv("VECTOR_DB_PATH", "memory/knowledge_base/chromadb"))
    EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
    
    # Workspace Subdirectories
    INPUT_DIR: Path = WORKSPACE_DIR / "input"
    OUTPUT_DIR: Path = WORKSPACE_DIR / "output"
    TEMP_DIR: Path = WORKSPACE_DIR / "temp"
    SESSIONS_DIR: Path = WORKSPACE_DIR / "sessions"
    
    @classmethod
    def validate(cls) -> bool:
        """
        Validate that all required settings are properly configured.
        
        Returns:
            bool: True if valid, raises ValueError otherwise
        """
        if not cls.GEMINI_API_KEY:
            raise ValueError(
                "GEMINI_API_KEY not found. Please set it in your .env file."
            )
        
        return True
    
    @classmethod
    def create_workspace_dirs(cls):
        """Create workspace directory structure if it doesn't exist."""
        for directory in [
            cls.WORKSPACE_DIR,
            cls.INPUT_DIR,
            cls.OUTPUT_DIR,
            cls.TEMP_DIR,
            cls.SESSIONS_DIR
        ]:
            directory.mkdir(parents=True, exist_ok=True)
    
    @classmethod
    def get_config_dict(cls) -> Dict[str, Any]:
        """Get all configuration as a dictionary."""
        return {
            "gemini_api_key": cls.GEMINI_API_KEY,
            "gemini_model": cls.GEMINI_MODEL,
            "temperature": cls.DEFAULT_TEMPERATURE,
            "max_tokens": cls.MAX_TOKENS,
            "project_name": cls.PROJECT_NAME,
            "workspace_dir": str(cls.WORKSPACE_DIR),
            "log_level": cls.LOG_LEVEL,
            "vector_db_path": str(cls.VECTOR_DB_PATH),
            "embedding_model": cls.EMBEDDING_MODEL,
        }


# Create singleton instance
settings = Settings()
