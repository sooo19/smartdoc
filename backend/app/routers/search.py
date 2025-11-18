"""
검색 API 라우터
AI 기반 검색 및 피드백 관리
"""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session
from datetime import datetime

from app.models.database import get_db, SearchHistory, Feedback
from app.services.ai_service import ai_service

router = APIRouter(prefix="/api/search", tags=["search"])


class SearchRequest(BaseModel):
    """검색 요청 모델"""
    query: str
    search_type: str = "ai"  # ai or filename


class FeedbackRequest(BaseModel):
    """피드백 요청 모델"""
    query: str
    answer: str
    rating: int  # 1 for thumbs up, -1 for thumbs down
    comment: Optional[str] = ""


@router.post("/ai")
async def ai_search(
    request: SearchRequest,
    db: Session = Depends(get_db)
):
    """
    AI 기반 문서 내용 검색
    
    - **query**: 검색 질문
    """
    try:
        # AI 답변 생성
        result = ai_service.generate_answer(request.query)
        
        # 검색 히스토리 저장
        history = SearchHistory(
            query=request.query,
            search_type="ai_search",
            result_count=len(result.get("sources", []))
        )
        db.add(history)
        db.commit()
        
        return result
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/history")
async def get_search_history(
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db)
):
    """
    검색 히스토리를 조회합니다.
    
    - **limit**: 반환할 히스토리 수 (최대 50)
    """
    history = db.query(SearchHistory).order_by(
        SearchHistory.search_date.desc()
    ).limit(limit).all()
    
    return {
        "history": [
            {
                "id": h.id,
                "query": h.query,
                "search_type": h.search_type,
                "result_count": h.result_count,
                "search_date": h.search_date.isoformat()
            }
            for h in history
        ]
    }


@router.post("/feedback")
async def submit_feedback(
    request: FeedbackRequest,
    db: Session = Depends(get_db)
):
    """
    답변에 대한 피드백을 제출합니다.
    
    - **query**: 원래 질문
    - **answer**: AI 답변
    - **rating**: 평가 (1: 좋아요, -1: 싫어요)
    - **comment**: 추가 코멘트 (옵션)
    """
    try:
        feedback = Feedback(
            query=request.query,
            answer=request.answer,
            rating=request.rating,
            comment=request.comment or ""
        )
        
        db.add(feedback)
        db.commit()
        
        return {"message": "피드백이 제출되었습니다. 감사합니다!"}
    
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/suggestions")
async def get_search_suggestions(db: Session = Depends(get_db)):
    """
    추천 검색 질문을 반환합니다.
    (최근 많이 검색된 질문 기반)
    """
    from sqlalchemy import func
    
    # 최근 많이 검색된 질문 (AI 검색만)
    popular_queries = db.query(
        SearchHistory.query,
        func.count(SearchHistory.id).label('count')
    ).filter(
        SearchHistory.search_type == "ai_search"
    ).group_by(
        SearchHistory.query
    ).order_by(
        func.count(SearchHistory.id).desc()
    ).limit(5).all()
    
    suggestions = [query for query, count in popular_queries]
    
    # 기본 추천 질문
    default_suggestions = [
        "시스템 배포 프로세스는?",
        "장애 발생 시 조치 방법은?",
        "운영 이관 절차 알려줘",
        "시스템 백업 방법은?",
        "로그 확인 방법 알려줘"
    ]
    
    # 부족하면 기본 추천으로 채우기
    if len(suggestions) < 5:
        suggestions.extend(default_suggestions[:5 - len(suggestions)])
    
    return {"suggestions": suggestions}

