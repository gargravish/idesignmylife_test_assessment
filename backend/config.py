"""Configuration module for the Assessment Platform."""

import os
from pydantic_settings import BaseSettings
from typing import Literal
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Google Cloud Config
    gemini_api_key: str = ""
    google_application_credentials: str = "./service_account.json"
    
    # Content Source
    google_drive_folder_id: str = ""
    scan_subfolders: bool = True
    
    # Test Logic
    num_questions: int = 15
    time_limit_minutes: int = 20
    test_difficulty: Literal["easy", "medium", "hard", "mix"] = "mix"
    mcq_ratio: float = 0.6
    
    # Application Settings
    app_port: int = 8000
    debug_mode: bool = False
    app_title: str = "idesignmylife: Assessment Platform"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
