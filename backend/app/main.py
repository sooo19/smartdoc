"""
SmartDoc Backend - FastAPI 메인 애플리케이션
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings
from app.models.database import init_db
from app.routers import documents, search

# FastAPI 앱 생성
app = FastAPI(
    title="SmartDoc API",
    description="문서 검색 및 AI 기반 질의응답 시스템",
    version="1.0.0"
)

# CORS 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 라우터 등록
app.include_router(documents.router)
app.include_router(search.router)


@app.on_event("startup")
async def startup_event():
    """애플리케이션 시작 시 실행"""
    # 데이터베이스 초기화
    init_db()
    print("✅ 데이터베이스 초기화 완료")
    print(f"✅ 업로드 디렉토리: {settings.upload_dir}")
    print(f"✅ ChromaDB 디렉토리: {settings.chroma_db_dir}")


@app.get("/")
async def root():
    """루트 엔드포인트"""
    return {
        "message": "SmartDoc API에 오신 것을 환영합니다!",
        "version": "1.0.0",
        "docs": "/docs",
        "status": "running"
    }


@app.get("/api/health")
async def health_check():
    """헬스 체크 엔드포인트"""
    return {
        "status": "healthy",
        "environment": settings.app_env,
        "openai_configured": bool(settings.openai_api_key)
    }


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """전역 예외 처리"""
    return JSONResponse(
        status_code=500,
        content={
            "message": "서버 오류가 발생했습니다.",
            "detail": str(exc) if settings.debug else "Internal Server Error"
        }
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug
    )

