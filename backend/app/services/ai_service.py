"""
AI 서비스
OpenAI GPT를 사용한 RAG 기반 질의응답 서비스
"""

from typing import List, Dict, Any
from langchain_openai import ChatOpenAI
from langchain.chains import ConversationalRetrievalChain
from langchain.prompts import PromptTemplate
from langchain.schema import HumanMessage, SystemMessage

from app.config import settings
from app.services.document_processor import document_processor


class AIService:
    """AI 기반 질의응답 서비스"""
    
    def __init__(self):
        """초기화: OpenAI LLM 설정"""
        self.llm = None
        
        # API 키가 있을 때만 초기화
        if settings.openai_api_key and settings.openai_api_key != "your_openai_api_key_here":
            try:
                self.llm = ChatOpenAI(
                    model="gpt-4",
                    temperature=0.3,  # 일관성 있는 답변을 위해 낮은 temperature
                    openai_api_key=settings.openai_api_key
                )
            except Exception as e:
                print(f"⚠️  ChatOpenAI 초기화 실패 (API 키 확인 필요): {e}")
        
        # 시스템 프롬프트
        self.system_prompt = """당신은 SmartDoc의 AI 어시스턴트입니다.
업로드된 문서들을 기반으로 사용자의 질문에 정확하고 상세하게 답변해야 합니다.

답변 시 다음 가이드라인을 따르세요:
1. 제공된 문서 내용만을 기반으로 답변하세요.
2. 문서에 없는 내용은 추측하지 말고, "문서에서 해당 정보를 찾을 수 없습니다"라고 답변하세요.
3. 답변은 한국어로, 명확하고 구조화된 형태로 작성하세요.
4. 프로세스나 절차를 설명할 때는 번호를 매겨 단계별로 설명하세요.
5. 전문 용어는 쉽게 풀어서 설명하세요.
6. 가능한 한 구체적인 정보(IP 주소, 경로, 명령어 등)를 포함하세요.

답변 형식:
- 간단한 인사와 함께 답변을 시작하세요.
- 본문은 명확하게 구조화하세요.
- 필요시 예시나 주의사항을 추가하세요.
"""
    
    def generate_answer(self, query: str) -> Dict[str, Any]:
        """
        사용자 질문에 대한 AI 답변을 생성합니다.
        
        Args:
            query: 사용자 질문
        
        Returns:
            답변 및 참고 문서 정보
        """
        # API 키 확인
        if not self.llm:
            return {
                "answer": "⚠️ OpenAI API 키가 설정되지 않았습니다.\n\n.env 파일에 OPENAI_API_KEY를 설정해주세요.\n\nAPI 키는 https://platform.openai.com/api-keys 에서 발급받을 수 있습니다.",
                "sources": [],
                "success": False
            }
        
        try:
            # 1. 관련 문서 검색
            relevant_docs = document_processor.search_similar_documents(
                query,
                k=settings.retrieval_k
            )
            
            if not relevant_docs:
                return {
                    "answer": "죄송합니다. 관련된 문서를 찾을 수 없습니다. 문서를 먼저 업로드해주세요.",
                    "sources": [],
                    "success": False
                }
            
            # 2. 컨텍스트 구성
            context = "\n\n---\n\n".join([
                f"[문서: {doc['metadata']['filename']}]\n{doc['content']}"
                for doc in relevant_docs
            ])
            
            # 3. 프롬프트 구성
            user_prompt = f"""다음은 관련 문서의 내용입니다:

{context}

사용자 질문: {query}

위 문서 내용을 바탕으로 사용자의 질문에 답변해주세요."""
            
            # 4. LLM 호출
            messages = [
                SystemMessage(content=self.system_prompt),
                HumanMessage(content=user_prompt)
            ]
            
            response = self.llm.invoke(messages)
            answer = response.content
            
            # 5. 출처 문서 정리
            sources = self._format_sources(relevant_docs)
            
            return {
                "answer": answer,
                "sources": sources,
                "success": True
            }
        
        except Exception as e:
            return {
                "answer": f"답변 생성 중 오류가 발생했습니다: {str(e)}",
                "sources": [],
                "success": False
            }
    
    def _format_sources(self, relevant_docs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        출처 문서 정보를 포맷팅합니다.
        
        Args:
            relevant_docs: 검색된 문서 청크 목록
        
        Returns:
            포맷팅된 출처 정보
        """
        # 문서별로 그룹화
        sources_dict = {}
        
        for doc in relevant_docs:
            filename = doc['metadata']['filename']
            
            if filename not in sources_dict:
                sources_dict[filename] = {
                    "filename": filename,
                    "category": doc['metadata'].get('category', '기타'),
                    "chunks": []
                }
            
            sources_dict[filename]["chunks"].append({
                "content": doc['content'][:200] + "...",  # 미리보기
                "similarity_score": doc['similarity_score']
            })
        
        # 리스트로 변환
        sources = list(sources_dict.values())
        
        # 유사도 점수로 정렬
        sources.sort(
            key=lambda x: max(chunk['similarity_score'] for chunk in x['chunks']),
            reverse=True
        )
        
        return sources
    
    def generate_summary(self, text: str, max_length: int = 500) -> str:
        """
        문서의 요약을 생성합니다.
        
        Args:
            text: 요약할 텍스트
            max_length: 최대 요약 길이
        
        Returns:
            요약된 텍스트
        """
        try:
            prompt = f"""다음 문서를 {max_length}자 이내로 간단히 요약해주세요:

{text}

요약:"""
            
            messages = [
                SystemMessage(content="당신은 문서 요약 전문가입니다. 핵심 내용을 간결하게 정리해주세요."),
                HumanMessage(content=prompt)
            ]
            
            response = self.llm.invoke(messages)
            return response.content
        
        except Exception as e:
            return f"요약 생성 실패: {str(e)}"


# 싱글톤 인스턴스
ai_service = AIService()

