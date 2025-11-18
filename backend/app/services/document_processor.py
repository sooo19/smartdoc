"""
문서 처리 서비스
파일 업로드, 텍스트 추출, 청크 분할, 벡터화를 담당합니다.
"""

import os
import uuid
from typing import List, Dict, Any
from datetime import datetime

from langchain_community.document_loaders import (
    PyPDFLoader,
    Docx2txtLoader,
    TextLoader,
    UnstructuredMarkdownLoader,
    UnstructuredExcelLoader
)
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma

from app.config import settings
from app.models.database import SessionLocal, Document


class DocumentProcessor:
    """문서 처리 및 벡터화를 담당하는 클래스"""
    
    def __init__(self):
        """초기화: 임베딩 및 벡터 스토어 설정"""
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap,
            length_function=len,
        )
        
        # API 키가 있을 때만 초기화
        self.embeddings = None
        self.vector_store = None
        
        if settings.openai_api_key and settings.openai_api_key != "your_openai_api_key_here":
            try:
                self.embeddings = OpenAIEmbeddings(
                    openai_api_key=settings.openai_api_key
                )
                
                self.vector_store = Chroma(
                    collection_name="smartdoc_documents",
                    embedding_function=self.embeddings,
                    persist_directory=settings.chroma_db_dir
                )
            except Exception as e:
                print(f"⚠️  OpenAI 초기화 실패 (API 키 확인 필요): {e}")
    
    def save_uploaded_file(self, file_content: bytes, original_filename: str) -> Dict[str, str]:
        """
        업로드된 파일을 저장합니다.
        
        Args:
            file_content: 파일 내용 (바이트)
            original_filename: 원본 파일명
        
        Returns:
            저장된 파일 정보 (filename, filepath, file_type)
        """
        # 파일 확장자 추출
        file_ext = os.path.splitext(original_filename)[1].lower()
        
        # 고유한 파일명 생성
        unique_filename = f"{uuid.uuid4()}{file_ext}"
        filepath = os.path.join(settings.upload_dir, unique_filename)
        
        # 파일 저장
        with open(filepath, "wb") as f:
            f.write(file_content)
        
        return {
            "filename": unique_filename,
            "filepath": filepath,
            "file_type": file_ext[1:]  # Remove the dot
        }
    
    def extract_text_from_file(self, filepath: str, file_type: str) -> str:
        """
        파일에서 텍스트를 추출합니다.
        
        Args:
            filepath: 파일 경로
            file_type: 파일 타입 (pdf, docx, txt, etc.)
        
        Returns:
            추출된 텍스트
        """
        try:
            if file_type == "pdf":
                loader = PyPDFLoader(filepath)
            elif file_type == "docx":
                loader = Docx2txtLoader(filepath)
            elif file_type == "txt":
                loader = TextLoader(filepath, encoding="utf-8")
            elif file_type == "md":
                loader = UnstructuredMarkdownLoader(filepath)
            elif file_type in ["xlsx", "xls"]:
                loader = UnstructuredExcelLoader(filepath)
            else:
                raise ValueError(f"Unsupported file type: {file_type}")
            
            documents = loader.load()
            text = "\n\n".join([doc.page_content for doc in documents])
            return text
        
        except Exception as e:
            raise Exception(f"Failed to extract text: {str(e)}")
    
    def process_and_store_document(
        self,
        file_content: bytes,
        original_filename: str,
        category: str = "기타",
        tags: str = ""
    ) -> Dict[str, Any]:
        """
        문서를 처리하고 벡터 DB에 저장합니다.
        
        Args:
            file_content: 파일 내용
            original_filename: 원본 파일명
            category: 문서 카테고리
            tags: 문서 태그 (쉼표로 구분)
        
        Returns:
            처리된 문서 정보
        """
        # API 키 확인
        if not self.vector_store:
            raise Exception("OpenAI API 키가 설정되지 않았습니다. .env 파일에 OPENAI_API_KEY를 설정해주세요.")
        
        db = SessionLocal()
        
        try:
            # 1. 파일 저장
            file_info = self.save_uploaded_file(file_content, original_filename)
            
            # 2. 텍스트 추출
            text = self.extract_text_from_file(
                file_info["filepath"],
                file_info["file_type"]
            )
            
            # 3. 텍스트를 청크로 분할
            text_chunks = self.text_splitter.split_text(text)
            
            # 4. 메타데이터와 함께 벡터 DB에 저장
            doc_id = str(uuid.uuid4())
            metadatas = [
                {
                    "document_id": doc_id,
                    "filename": original_filename,
                    "category": category,
                    "chunk_index": i,
                    "total_chunks": len(text_chunks)
                }
                for i in range(len(text_chunks))
            ]
            
            self.vector_store.add_texts(
                texts=text_chunks,
                metadatas=metadatas
            )
            
            # 5. 문서 메타데이터를 DB에 저장
            document = Document(
                filename=file_info["filename"],
                original_filename=original_filename,
                filepath=file_info["filepath"],
                file_size=len(file_content),
                file_type=file_info["file_type"],
                category=category,
                tags=tags,
                status="processed"
            )
            
            db.add(document)
            db.commit()
            db.refresh(document)
            
            return {
                "id": document.id,
                "filename": original_filename,
                "file_type": file_info["file_type"],
                "file_size": len(file_content),
                "category": category,
                "tags": tags,
                "chunks_created": len(text_chunks),
                "status": "success"
            }
        
        except Exception as e:
            db.rollback()
            raise Exception(f"Failed to process document: {str(e)}")
        
        finally:
            db.close()
    
    def search_similar_documents(self, query: str, k: int = None) -> List[Dict[str, Any]]:
        """
        질문과 유사한 문서 청크를 검색합니다.
        
        Args:
            query: 검색 질문
            k: 반환할 결과 수 (기본값: settings.retrieval_k)
        
        Returns:
            유사한 문서 청크 목록
        """
        # API 키 확인
        if not self.vector_store:
            raise Exception("OpenAI API 키가 설정되지 않았습니다.")
        
        if k is None:
            k = settings.retrieval_k
        
        results = self.vector_store.similarity_search_with_score(query, k=k)
        
        formatted_results = []
        for doc, score in results:
            formatted_results.append({
                "content": doc.page_content,
                "metadata": doc.metadata,
                "similarity_score": float(score)
            })
        
        return formatted_results
    
    def delete_document(self, document_id: int) -> bool:
        """
        문서를 삭제합니다 (DB 및 파일).
        
        Args:
            document_id: 문서 ID
        
        Returns:
            성공 여부
        """
        db = SessionLocal()
        
        try:
            document = db.query(Document).filter(Document.id == document_id).first()
            
            if not document:
                return False
            
            # 파일 삭제
            if os.path.exists(document.filepath):
                os.remove(document.filepath)
            
            # DB에서 삭제
            db.delete(document)
            db.commit()
            
            return True
        
        except Exception as e:
            db.rollback()
            raise Exception(f"Failed to delete document: {str(e)}")
        
        finally:
            db.close()


# 싱글톤 인스턴스
document_processor = DocumentProcessor()

