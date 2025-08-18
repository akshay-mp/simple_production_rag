"""
Configuration settings for Redis RAG System
"""
import os
from dotenv import load_dotenv

load_dotenv()

# Redis Configuration
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")

# Google AI Configuration
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "models/embedding-001")
CHAT_MODEL = os.getenv("CHAT_MODEL", "gemini-2.0-flash")

# Database Configuration
DATABASE_NAME = os.getenv("DATABASE_NAME", "app_data.db")

# Document Processing Configuration
DEFAULT_CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "1000"))
DEFAULT_CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "150"))

# Upload Configuration
TEMP_UPLOAD_DIR = os.getenv("TEMP_UPLOAD_DIR", "temp_uploads")
MAX_FILE_SIZE_MB = int(os.getenv("MAX_FILE_SIZE_MB", "50"))

# UI Configuration
APP_TITLE = os.getenv("APP_TITLE", "Redis RAG Chat System")
PAGE_ICON = os.getenv("PAGE_ICON", "📚")

# Validation
if not GOOGLE_API_KEY:
    raise ValueError("GOOGLE_API_KEY environment variable is required")
