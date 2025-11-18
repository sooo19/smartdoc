"""
애플리케이션 설정 관리
환경 변수를 로드하고 전역 설정을 제공합니다.
"""

import os
from typing import List
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()


class Settings(BaseSettings):
    """애플리케이션 전역 설정"""
    
    # OpenAI 설정
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    
    # 데이터베이스 설정
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./smartdoc.db")
    
    # 파일 업로드 설정
    upload_dir: str = os.getenv("UPLOAD_DIR", "./uploads")
    max_file_size: int = int(os.getenv("MAX_FILE_SIZE", "10485760"))  # 10MB
    allowed_extensions: List[str] = [".pdf", ".docx", ".txt", ".md", ".xlsx"]
    
    # ChromaDB 설정
    chroma_db_dir: str = os.getenv("CHROMA_DB_DIR", "./chroma_db")
    
    # 애플리케이션 설정
    app_env: str = os.getenv("APP_ENV", "development")
    debug: bool = os.getenv("DEBUG", "True").lower() == "true"
    
    # CORS 설정
    cors_origins: List[str] = [
        "http://localhost:5173",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:3000",
    ]
    
    # RAG 설정
    chunk_size: int = 1000
    chunk_overlap: int = 200
    retrieval_k: int = 5  # 검색 시 반환할 청크 수
    
    class Config:
        env_file = ".env"


settings = Settings()

# 업로드 디렉토리 생성
os.makedirs(settings.upload_dir, exist_ok=True)
os.makedirs(settings.chroma_db_dir, exist_ok=True)

