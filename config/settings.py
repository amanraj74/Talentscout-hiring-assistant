"""
Configuration settings for TalentScout Hiring Assistant
Loads environment variables and manages application configuration
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Settings:
    """Application configuration settings"""
    
    # API Configuration
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    GROQ_MODEL: str = os.getenv("GROQ_MODEL", "llama-3.1-70b-versatile")
    
    # Application Settings
    APP_NAME: str = os.getenv("APP_NAME", "TalentScout Hiring Assistant")
    COMPANY_NAME: str = os.getenv("COMPANY_NAME", "TalentScout")
    MAX_QUESTIONS_PER_TECH: int = int(os.getenv("MAX_QUESTIONS_PER_TECH", "5"))
    
    # Conversation Settings
    MAX_RETRY_ATTEMPTS: int = 3
    SESSION_TIMEOUT: int = 1800  # 30 minutes
    
    # Data Storage
    DATA_DIR: str = "data"
    CANDIDATES_FILE: str = os.path.join(DATA_DIR, "candidates.json")
    
    # Validation Patterns
    PHONE_REGIONS: list = ["IN", "US", "GB"]  # Supported regions
    
    # Exit Keywords
    EXIT_KEYWORDS: list = [
        "bye", "goodbye", "exit", "quit", "end", 
        "stop", "terminate", "cancel", "close"
    ]
    
    @classmethod
    def validate(cls) -> bool:
        """Validate critical settings"""
        if not cls.GROQ_API_KEY:
            raise ValueError("GROQ_API_KEY not found in environment variables")
        return True

# Create global settings instance
settings = Settings()
