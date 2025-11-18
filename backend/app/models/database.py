"""
데이터베이스 모델 및 세션 관리
SQLAlchemy를 사용한 ORM 모델 정의
"""

from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Float, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.config import settings

# 데이터베이스 엔진 생성
engine = create_engine(
    settings.database_url,
    connect_args={"check_same_thread": False} if "sqlite" in settings.database_url else {}
)

# 세션 생성
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base 클래스
Base = declarative_base()


class Document(Base):
    """문서 메타데이터를 저장하는 모델"""
    __tablename__ = "documents"
    
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255), nullable=False)
    original_filename = Column(String(255), nullable=False)
    filepath = Column(String(500), nullable=False)
    file_size = Column(Integer, nullable=False)  # bytes
    file_type = Column(String(50), nullable=False)  # pdf, docx, etc.
    category = Column(String(100), default="기타")
    tags = Column(Text, default="")  # 쉼표로 구분된 태그
    upload_date = Column(DateTime, default=datetime.utcnow)
    status = Column(String(50), default="processed")  # uploaded, processing, processed, failed
    
    def __repr__(self):
        return f"<Document(id={self.id}, filename={self.filename})>"


class SearchHistory(Base):
    """검색 히스토리를 저장하는 모델"""
    __tablename__ = "search_history"
    
    id = Column(Integer, primary_key=True, index=True)
    query = Column(Text, nullable=False)
    search_type = Column(String(50), nullable=False)  # ai_search, filename_search
    result_count = Column(Integer, default=0)
    search_date = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<SearchHistory(id={self.id}, query={self.query})>"


class Feedback(Base):
    """답변 피드백을 저장하는 모델"""
    __tablename__ = "feedback"
    
    id = Column(Integer, primary_key=True, index=True)
    query = Column(Text, nullable=False)
    answer = Column(Text, nullable=False)
    rating = Column(Integer, nullable=False)  # 1: 👍, -1: 👎
    comment = Column(Text, default="")
    created_date = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<Feedback(id={self.id}, rating={self.rating})>"


# 데이터베이스 초기화 함수
def init_db():
    """데이터베이스 테이블 생성"""
    Base.metadata.create_all(bind=engine)


# 데이터베이스 세션 의존성
def get_db():
    """데이터베이스 세션 의존성 주입"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

