"""
문서 관리 API 라우터
문서 업로드, 조회, 삭제 등의 엔드포인트
"""

from typing import List, Optional
from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_, func

from app.models.database import get_db, Document
from app.services.document_processor import document_processor

router = APIRouter(prefix="/api/documents", tags=["documents"])


@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    category: str = Form("기타"),
    tags: str = Form(""),
    db: Session = Depends(get_db)
):
    """
    문서를 업로드하고 처리합니다.
    
    - **file**: 업로드할 파일 (PDF, DOCX, TXT, MD, XLSX)
    - **category**: 문서 카테고리 (기본값: 기타)
    - **tags**: 문서 태그 (쉼표로 구분)
    """
    try:
        # 파일 읽기
        file_content = await file.read()
        
        # 파일 크기 체크
        if len(file_content) > 10 * 1024 * 1024:  # 10MB
            raise HTTPException(status_code=400, detail="파일 크기는 10MB 이하여야 합니다.")
        
        # 파일 확장자 체크
        import os
        file_ext = os.path.splitext(file.filename)[1].lower()
        allowed_extensions = [".pdf", ".docx", ".txt", ".md", ".xlsx", ".xls"]
        
        if file_ext not in allowed_extensions:
            raise HTTPException(
                status_code=400,
                detail=f"지원하지 않는 파일 형식입니다. 지원 형식: {', '.join(allowed_extensions)}"
            )
        
        # 문서 처리 및 저장
        result = document_processor.process_and_store_document(
            file_content=file_content,
            original_filename=file.filename,
            category=category,
            tags=tags
        )
        
        return {
            "message": "문서가 성공적으로 업로드되었습니다.",
            "document": result
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/")
async def list_documents(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    category: Optional[str] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    문서 목록을 조회합니다.
    
    - **skip**: 건너뛸 문서 수 (페이지네이션)
    - **limit**: 반환할 문서 수 (최대 100)
    - **category**: 카테고리 필터 (옵션)
    - **search**: 파일명 검색 (옵션)
    """
    query = db.query(Document)
    
    # 카테고리 필터
    if category:
        query = query.filter(Document.category == category)
    
    # 파일명 검색
    if search:
        query = query.filter(
            or_(
                Document.original_filename.ilike(f"%{search}%"),
                Document.tags.ilike(f"%{search}%")
            )
        )
    
    # 총 개수
    total = query.count()
    
    # 페이지네이션
    documents = query.order_by(Document.upload_date.desc()).offset(skip).limit(limit).all()
    
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "documents": [
            {
                "id": doc.id,
                "filename": doc.original_filename,
                "file_type": doc.file_type,
                "file_size": doc.file_size,
                "category": doc.category,
                "tags": doc.tags.split(",") if doc.tags else [],
                "upload_date": doc.upload_date.isoformat(),
                "status": doc.status
            }
            for doc in documents
        ]
    }


@router.get("/stats")
async def get_statistics(db: Session = Depends(get_db)):
    """
    문서 통계 정보를 반환합니다.
    """
    total_documents = db.query(func.count(Document.id)).scalar()
    
    # 카테고리별 개수
    categories = db.query(
        Document.category,
        func.count(Document.id).label('count')
    ).group_by(Document.category).all()
    
    # 파일 타입별 개수
    file_types = db.query(
        Document.file_type,
        func.count(Document.id).label('count')
    ).group_by(Document.file_type).all()
    
    return {
        "total_documents": total_documents,
        "categories": [{"name": cat, "count": count} for cat, count in categories],
        "file_types": [{"type": ftype, "count": count} for ftype, count in file_types]
    }


@router.get("/{document_id}")
async def get_document(document_id: int, db: Session = Depends(get_db)):
    """
    특정 문서의 상세 정보를 조회합니다.
    """
    document = db.query(Document).filter(Document.id == document_id).first()
    
    if not document:
        raise HTTPException(status_code=404, detail="문서를 찾을 수 없습니다.")
    
    return {
        "id": document.id,
        "filename": document.original_filename,
        "file_type": document.file_type,
        "file_size": document.file_size,
        "category": document.category,
        "tags": document.tags.split(",") if document.tags else [],
        "upload_date": document.upload_date.isoformat(),
        "status": document.status
    }


@router.delete("/{document_id}")
async def delete_document(document_id: int, db: Session = Depends(get_db)):
    """
    문서를 삭제합니다.
    """
    try:
        success = document_processor.delete_document(document_id)
        
        if not success:
            raise HTTPException(status_code=404, detail="문서를 찾을 수 없습니다.")
        
        return {"message": "문서가 성공적으로 삭제되었습니다."}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/search/filename")
async def search_by_filename(
    query: str = Query(..., min_length=1),
    db: Session = Depends(get_db)
):
    """
    파일명으로 문서를 검색합니다 (Everything 스타일).
    
    - **query**: 검색할 파일명
    """
    documents = db.query(Document).filter(
        or_(
            Document.original_filename.ilike(f"%{query}%"),
            Document.tags.ilike(f"%{query}%")
        )
    ).order_by(Document.upload_date.desc()).all()
    
    return {
        "query": query,
        "count": len(documents),
        "documents": [
            {
                "id": doc.id,
                "filename": doc.original_filename,
                "file_type": doc.file_type,
                "file_size": doc.file_size,
                "category": doc.category,
                "tags": doc.tags.split(",") if doc.tags else [],
                "upload_date": doc.upload_date.isoformat()
            }
            for doc in documents
        ]
    }

