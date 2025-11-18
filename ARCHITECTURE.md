# 🏗️ SmartDoc 프로젝트 구조 및 코드 상세 설명

이 문서는 개발자 관점에서 SmartDoc 프로젝트의 구조와 핵심 코드를 상세히 설명합니다.

---

## 📂 전체 프로젝트 구조

```
smartdoc/
│
├── backend/                          # Python FastAPI 백엔드
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                  # FastAPI 앱 진입점
│   │   ├── config.py                # 전역 설정 관리
│   │   │
│   │   ├── models/                  # 데이터 모델
│   │   │   ├── __init__.py
│   │   │   └── database.py          # SQLAlchemy ORM 모델
│   │   │
│   │   ├── routers/                 # API 라우터 (엔드포인트)
│   │   │   ├── __init__.py
│   │   │   ├── documents.py         # 문서 관련 API
│   │   │   └── search.py            # 검색 관련 API
│   │   │
│   │   └── services/                # 비즈니스 로직
│   │       ├── __init__.py
│   │       ├── document_processor.py # 문서 처리 및 벡터화
│   │       └── ai_service.py        # AI 답변 생성
│   │
│   ├── uploads/                     # 업로드된 파일 저장소
│   ├── chroma_db/                   # ChromaDB 벡터 저장소
│   ├── requirements.txt             # Python 패키지 의존성
│   ├── .env.example                 # 환경 변수 템플릿
│   └── .gitignore
│
├── frontend/                         # React TypeScript 프론트엔드
│   ├── src/
│   │   ├── components/              # 재사용 가능한 UI 컴포넌트
│   │   │   ├── Layout.tsx           # 공통 레이아웃
│   │   │   ├── SearchBar.tsx        # 검색 입력
│   │   │   ├── AIAnswer.tsx         # AI 답변 표시
│   │   │   ├── DocumentList.tsx     # 문서 목록
│   │   │   └── UploadModal.tsx      # 업로드 모달
│   │   │
│   │   ├── pages/                   # 페이지 컴포넌트
│   │   │   ├── HomePage.tsx         # 메인 검색 페이지
│   │   │   ├── DocumentsPage.tsx    # 문서 관리 페이지
│   │   │   └── UploadPage.tsx       # 업로드 페이지
│   │   │
│   │   ├── services/
│   │   │   └── api.ts               # Axios 기반 API 클라이언트
│   │   │
│   │   ├── types/
│   │   │   └── index.ts             # TypeScript 타입 정의
│   │   │
│   │   ├── lib/
│   │   │   └── utils.ts             # 유틸리티 함수
│   │   │
│   │   ├── App.tsx                  # 앱 루트 컴포넌트
│   │   ├── main.tsx                 # React 진입점
│   │   └── index.css                # 전역 스타일
│   │
│   ├── index.html
│   ├── package.json
│   ├── tsconfig.json
│   ├── vite.config.ts
│   ├── tailwind.config.js
│   └── .gitignore
│
├── README.md                        # 프로젝트 개요 및 설치 가이드
└── ARCHITECTURE.md                  # 이 파일
```

---

## 🔧 백엔드 아키텍처

### 레이어 구조

```
┌─────────────────────────────────────────┐
│         API Layer (Routers)             │  ← HTTP 요청 처리
├─────────────────────────────────────────┤
│      Business Logic (Services)          │  ← 핵심 비즈니스 로직
├─────────────────────────────────────────┤
│         Data Layer (Models)             │  ← 데이터 접근
├─────────────────────────────────────────┤
│    External Services (OpenAI, ChromaDB) │  ← 외부 서비스
└─────────────────────────────────────────┘
```

---

## 📄 백엔드 코드 상세 설명

### 1. `app/main.py` - FastAPI 애플리케이션 진입점

**역할:**
- FastAPI 앱 초기화
- CORS 미들웨어 설정
- 라우터 등록
- 애플리케이션 시작/종료 이벤트 처리

**핵심 코드:**
```python
app = FastAPI(
    title="SmartDoc API",
    description="문서 검색 및 AI 기반 질의응답 시스템",
    version="1.0.0"
)

# CORS 설정 - 프론트엔드에서 API 호출 가능하도록
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,  # 허용할 출처
    allow_credentials=True,
    allow_methods=["*"],                  # 모든 HTTP 메서드 허용
    allow_headers=["*"],                  # 모든 헤더 허용
)

# 라우터 등록
app.include_router(documents.router)     # /api/documents/*
app.include_router(search.router)        # /api/search/*

@app.on_event("startup")
async def startup_event():
    """앱 시작 시 DB 초기화"""
    init_db()
```

**개발자 포인트:**
- `startup_event`에서 데이터베이스 테이블이 자동 생성됨
- CORS 설정은 프론트엔드 개발 시 필수
- `/docs` 엔드포인트에서 자동 생성된 API 문서 확인 가능

---

### 2. `app/config.py` - 설정 관리

**역할:**
- 환경 변수 로드 및 관리
- 전역 설정 값 제공
- Pydantic Settings를 사용한 타입 안전성 보장

**핵심 코드:**
```python
class Settings(BaseSettings):
    """애플리케이션 전역 설정"""
    
    # OpenAI 설정
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    
    # 데이터베이스 설정
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./smartdoc.db")
    
    # 파일 업로드 설정
    upload_dir: str = os.getenv("UPLOAD_DIR", "./uploads")
    max_file_size: int = int(os.getenv("MAX_FILE_SIZE", "10485760"))
    
    # ChromaDB 설정
    chroma_db_dir: str = os.getenv("CHROMA_DB_DIR", "./chroma_db")
    
    # RAG 설정
    chunk_size: int = 1000          # 문서 청크 크기
    chunk_overlap: int = 200        # 청크 간 오버랩
    retrieval_k: int = 5            # 검색 시 반환할 청크 수

settings = Settings()
```

**개발자 포인트:**
- `.env` 파일에서 환경 변수를 읽어옴
- 기본값이 설정되어 있어 `.env` 파일이 없어도 동작 가능 (개발용)
- `chunk_size`와 `chunk_overlap`은 RAG 성능에 중요한 파라미터

---

### 3. `app/models/database.py` - 데이터베이스 모델

**역할:**
- SQLAlchemy ORM 모델 정의
- 데이터베이스 세션 관리
- 메타데이터 저장용 테이블 구조

**핵심 모델:**

#### Document 모델
```python
class Document(Base):
    """문서 메타데이터를 저장하는 모델"""
    __tablename__ = "documents"
    
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255), nullable=False)           # 저장된 파일명
    original_filename = Column(String(255), nullable=False)  # 원본 파일명
    filepath = Column(String(500), nullable=False)           # 파일 경로
    file_size = Column(Integer, nullable=False)              # 파일 크기 (bytes)
    file_type = Column(String(50), nullable=False)           # 파일 타입
    category = Column(String(100), default="기타")           # 카테고리
    tags = Column(Text, default="")                          # 쉼표로 구분된 태그
    upload_date = Column(DateTime, default=datetime.utcnow)  # 업로드 날짜
    status = Column(String(50), default="processed")         # 처리 상태
```

**왜 DB가 필요한가?**
- 벡터 DB(ChromaDB)는 임베딩만 저장 → 메타데이터는 별도 저장 필요
- 파일명 검색, 필터링, 정렬 등의 작업에 RDB가 효율적
- 업로드 날짜, 카테고리, 태그 등의 구조화된 데이터 관리

#### SearchHistory 모델
```python
class SearchHistory(Base):
    """검색 히스토리 저장"""
    __tablename__ = "search_history"
    
    id = Column(Integer, primary_key=True, index=True)
    query = Column(Text, nullable=False)                     # 검색 질문
    search_type = Column(String(50), nullable=False)         # ai_search, filename_search
    result_count = Column(Integer, default=0)                # 결과 개수
    search_date = Column(DateTime, default=datetime.utcnow)  # 검색 날짜
```

**개발자 포인트:**
- SQLite는 개발용으로 적합, 프로덕션에서는 PostgreSQL 권장
- `get_db()` 함수는 FastAPI의 의존성 주입으로 사용됨
- 세션은 요청이 끝나면 자동으로 닫힘

---

### 4. `app/services/document_processor.py` - 문서 처리 서비스

**역할:**
- 파일 업로드 처리
- 텍스트 추출 (PDF, DOCX 등)
- 텍스트 청킹 (분할)
- 벡터화 및 ChromaDB 저장
- 유사 문서 검색

**핵심 클래스:**

```python
class DocumentProcessor:
    def __init__(self):
        # OpenAI 임베딩 모델 초기화
        self.embeddings = OpenAIEmbeddings(
            openai_api_key=settings.openai_api_key
        )
        
        # 텍스트 분할기 초기화
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.chunk_size,      # 1000자
            chunk_overlap=settings.chunk_overlap, # 200자
            length_function=len,
        )
        
        # 벡터 스토어 초기화
        self.vector_store = Chroma(
            collection_name="smartdoc_documents",
            embedding_function=self.embeddings,
            persist_directory=settings.chroma_db_dir
        )
```

**주요 메서드:**

#### 1) `process_and_store_document()` - 문서 처리 파이프라인
```python
def process_and_store_document(self, file_content, original_filename, category, tags):
    # 1. 파일 저장
    file_info = self.save_uploaded_file(file_content, original_filename)
    
    # 2. 텍스트 추출
    text = self.extract_text_from_file(file_info["filepath"], file_info["file_type"])
    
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
    
    self.vector_store.add_texts(texts=text_chunks, metadatas=metadatas)
    
    # 5. 문서 메타데이터를 SQLite DB에 저장
    document = Document(...)
    db.add(document)
    db.commit()
```

**왜 청킹(Chunking)이 필요한가?**
- LLM의 컨텍스트 윈도우 제한
- 더 정확한 유사도 검색 가능
- 메모리 효율성

**청킹 전략:**
- `RecursiveCharacterTextSplitter` 사용: 문장 구조를 고려하여 분할
- `chunk_size=1000`: 청크당 1000자 (약 2-3 문단)
- `chunk_overlap=200`: 청크 간 200자 중복 (컨텍스트 유지)

#### 2) `search_similar_documents()` - 유사 문서 검색
```python
def search_similar_documents(self, query, k=5):
    """질문과 유사한 문서 청크를 검색"""
    results = self.vector_store.similarity_search_with_score(query, k=k)
    
    formatted_results = []
    for doc, score in results:
        formatted_results.append({
            "content": doc.page_content,
            "metadata": doc.metadata,
            "similarity_score": float(score)
        })
    
    return formatted_results
```

**개발자 포인트:**
- 싱글톤 패턴으로 구현 (`document_processor = DocumentProcessor()`)
- ChromaDB는 자동으로 임베딩 생성 및 유사도 검색 수행
- 유사도 점수가 낮을수록 유사함 (거리 기반)

---

### 5. `app/services/ai_service.py` - AI 답변 생성 서비스

**역할:**
- RAG 파이프라인 구현
- OpenAI GPT-4를 사용한 답변 생성
- 프롬프트 엔지니어링
- 출처 문서 포맷팅

**핵심 클래스:**

```python
class AIService:
    def __init__(self):
        # GPT-4 모델 초기화
        self.llm = ChatOpenAI(
            model="gpt-4",
            temperature=0.3,  # 일관성 있는 답변 (0에 가까울수록 일관적)
            openai_api_key=settings.openai_api_key
        )
        
        # 시스템 프롬프트 정의
        self.system_prompt = """당신은 SmartDoc의 AI 어시스턴트입니다.
업로드된 문서들을 기반으로 사용자의 질문에 정확하고 상세하게 답변해야 합니다.

답변 시 다음 가이드라인을 따르세요:
1. 제공된 문서 내용만을 기반으로 답변하세요.
2. 문서에 없는 내용은 추측하지 말고, "문서에서 해당 정보를 찾을 수 없습니다"라고 답변하세요.
...
"""
```

**RAG 파이프라인:**

```python
def generate_answer(self, query):
    # 1. 관련 문서 검색 (Retrieval)
    relevant_docs = document_processor.search_similar_documents(query, k=5)
    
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
    
    # 4. LLM 호출 (Augmented Generation)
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
```

**프롬프트 엔지니어링 포인트:**
- **System Prompt**: AI의 역할과 행동 방식 정의
- **Context Injection**: 검색된 문서 청크를 컨텍스트로 제공
- **Grounding**: "문서 내용만 기반으로" 명시하여 환각(Hallucination) 방지
- **Temperature 0.3**: 일관성과 창의성의 균형

**개발자 포인트:**
- `temperature` 값 조정으로 답변 스타일 변경 가능
- `k` 값(검색 청크 수)이 많을수록 정확도 ↑, 비용 ↑
- 시스템 프롬프트 최적화가 답변 품질에 큰 영향

---

### 6. `app/routers/documents.py` - 문서 API 라우터

**역할:**
- 문서 관련 HTTP 엔드포인트 정의
- 요청 검증 및 응답 반환
- 비즈니스 로직은 서비스 레이어에 위임

**주요 엔드포인트:**

#### 1) 문서 업로드
```python
@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    category: str = Form("기타"),
    tags: str = Form(""),
    db: Session = Depends(get_db)
):
    # 파일 읽기
    file_content = await file.read()
    
    # 파일 크기 체크
    if len(file_content) > 10 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="파일 크기는 10MB 이하여야 합니다.")
    
    # 문서 처리
    result = document_processor.process_and_store_document(
        file_content=file_content,
        original_filename=file.filename,
        category=category,
        tags=tags
    )
    
    return {"message": "문서가 성공적으로 업로드되었습니다.", "document": result}
```

#### 2) 문서 목록 조회 (페이지네이션 + 필터링)
```python
@router.get("/")
async def list_documents(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    category: Optional[str] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = db.query(Document)
    
    # 카테고리 필터
    if category:
        query = query.filter(Document.category == category)
    
    # 파일명 검색 (LIKE 검색)
    if search:
        query = query.filter(
            or_(
                Document.original_filename.ilike(f"%{search}%"),
                Document.tags.ilike(f"%{search}%")
            )
        )
    
    total = query.count()
    documents = query.order_by(Document.upload_date.desc()).offset(skip).limit(limit).all()
    
    return {"total": total, "skip": skip, "limit": limit, "documents": [...]}
```

**개발자 포인트:**
- `Depends(get_db)`: FastAPI의 의존성 주입으로 DB 세션 자동 관리
- `Query()`, `Form()`, `File()`: FastAPI의 데이터 검증
- `HTTPException`: 표준 HTTP 에러 응답

---

### 7. `app/routers/search.py` - 검색 API 라우터

**역할:**
- AI 검색 엔드포인트
- 검색 히스토리 관리
- 피드백 수집

**주요 엔드포인트:**

#### AI 검색
```python
@router.post("/ai")
async def ai_search(request: SearchRequest, db: Session = Depends(get_db)):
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
```

**개발자 포인트:**
- Pydantic 모델(`SearchRequest`)로 요청 데이터 검증
- 히스토리는 비동기로 저장하여 응답 속도 향상 가능 (선택사항)

---

## 🎨 프론트엔드 아키텍처

### 컴포넌트 계층 구조

```
App.tsx
  └─ Layout.tsx (공통 레이아웃)
      ├─ HomePage (/)
      │   ├─ SearchBar
      │   ├─ AIAnswer
      │   └─ DocumentList
      │
      ├─ DocumentsPage (/documents)
      │   └─ DocumentList
      │
      └─ UploadPage (/upload)
          └─ UploadModal
```

---

## 📄 프론트엔드 코드 상세 설명

### 1. `src/main.tsx` - React 진입점

**역할:**
- React 앱 초기화
- React Query 설정
- React Router 설정

```typescript
const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      refetchOnWindowFocus: false,  // 창 포커스 시 자동 리페치 비활성화
      retry: 1,                     // 실패 시 1회 재시도
      staleTime: 5 * 60 * 1000,     // 5분간 데이터를 fresh로 간주
    },
  },
})

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <App />
      </BrowserRouter>
    </QueryClientProvider>
  </React.StrictMode>,
)
```

**개발자 포인트:**
- React Query: 서버 상태 관리 (캐싱, 리페칭, 낙관적 업데이트)
- BrowserRouter: HTML5 History API 기반 라우팅

---

### 2. `src/services/api.ts` - API 클라이언트

**역할:**
- Axios 인스턴스 생성
- 모든 API 호출 함수 정의
- 타입 안전성 보장

```typescript
const api = axios.create({
  baseURL: '/api',  // Vite 프록시를 통해 백엔드로 전달
  headers: {
    'Content-Type': 'application/json',
  },
});

export const documentAPI = {
  upload: async (file: File, category: string, tags: string): Promise<UploadResponse> => {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('category', category);
    formData.append('tags', tags);
    
    const response = await api.post('/documents/upload', formData, {
      headers: {'Content-Type': 'multipart/form-data'},
    });
    
    return response.data;
  },
  
  list: async (params) => { ... },
  delete: async (id) => { ... },
};

export const searchAPI = {
  aiSearch: async (query) => { ... },
  feedback: async (data) => { ... },
};
```

**개발자 포인트:**
- API 함수들은 타입스크립트로 타입 안전성 보장
- `FormData`: 파일 업로드 시 사용
- Vite의 프록시 설정으로 CORS 문제 해결 (`vite.config.ts`)

---

### 3. `src/types/index.ts` - TypeScript 타입 정의

**역할:**
- 백엔드 API 응답 타입 정의
- 프론트엔드 컴포넌트 Props 타입 정의

```typescript
export interface Document {
  id: number;
  filename: string;
  file_type: string;
  file_size: number;
  category: string;
  tags: string[];
  upload_date: string;
  status: string;
}

export interface SearchResult {
  answer: string;
  sources: DocumentSource[];
  success: boolean;
}

export interface DocumentSource {
  filename: string;
  category: string;
  chunks: {
    content: string;
    similarity_score: number;
  }[];
}
```

**개발자 포인트:**
- 백엔드 API 응답과 일치하도록 타입 정의
- 타입 불일치 시 컴파일 에러 발생 → 런타임 에러 방지

---

### 4. `src/components/SearchBar.tsx` - 검색바 컴포넌트

**역할:**
- 사용자 검색 입력 받기
- AI 검색 / 파일명 검색 선택
- 로딩 상태 표시

```typescript
interface SearchBarProps {
  onSearch: (query: string, searchType: 'ai' | 'filename') => void;
  isLoading?: boolean;
  placeholder?: string;
}

export default function SearchBar({ onSearch, isLoading, placeholder }: SearchBarProps) {
  const [query, setQuery] = useState('');
  const [searchType, setSearchType] = useState<'ai' | 'filename'>('ai');

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (query.trim()) {
      onSearch(query.trim(), searchType);
    }
  };

  return (
    <form onSubmit={handleSubmit}>
      <input
        type="text"
        value={query}
        onChange={(e) => setQuery(e.target.value)}
        placeholder={placeholder}
        disabled={isLoading}
      />
      
      <button type="submit" onClick={() => setSearchType('ai')}>
        AI 답변 검색
      </button>
      
      <button type="submit" onClick={() => setSearchType('filename')}>
        문서명 검색
      </button>
    </form>
  );
}
```

**개발자 포인트:**
- Controlled Component: React 상태로 input 값 관리
- `disabled={isLoading}`: 검색 중 중복 요청 방지

---

### 5. `src/components/AIAnswer.tsx` - AI 답변 표시 컴포넌트

**역할:**
- AI 답변 렌더링
- 출처 문서 표시 (접기/펴기)
- 피드백 버튼 (👍/👎)

```typescript
export default function AIAnswer({ query, result }: AIAnswerProps) {
  const [feedbackGiven, setFeedbackGiven] = useState(false);
  const [expandedSources, setExpandedSources] = useState<Set<number>>(new Set());

  const handleFeedback = async (rating: number) => {
    if (feedbackGiven) return;
    
    await searchAPI.feedback({ query, answer: result.answer, rating });
    setFeedbackGiven(true);
  };

  return (
    <div>
      {/* AI 답변 */}
      <div>
        <h3>AI 답변</h3>
        <button onClick={() => handleFeedback(1)}>👍</button>
        <button onClick={() => handleFeedback(-1)}>👎</button>
        <div>{result.answer}</div>
      </div>

      {/* 참고 문서 */}
      <div>
        <h3>참고 문서 ({result.sources.length}개)</h3>
        {result.sources.map((source, index) => (
          <div key={index}>
            <button onClick={() => toggleSource(index)}>
              {source.filename}
            </button>
            {expandedSources.has(index) && (
              <div>
                {source.chunks.map((chunk, i) => (
                  <p key={i}>{chunk.content}</p>
                ))}
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
```

**개발자 포인트:**
- `Set<number>`: 여러 출처를 동시에 펼칠 수 있도록
- 피드백은 한 번만 제출 가능 (`feedbackGiven` 상태)

---

### 6. `src/pages/HomePage.tsx` - 메인 페이지

**역할:**
- 검색 UI 제공
- 통계 및 추천 검색어 표시
- 검색 결과 표시

```typescript
export default function HomePage() {
  const [searchResult, setSearchResult] = useState<SearchResult | null>(null);
  const [searching, setSearching] = useState(false);

  // React Query로 통계 데이터 가져오기
  const { data: stats } = useQuery({
    queryKey: ['stats'],
    queryFn: documentAPI.stats,
  });

  const handleSearch = async (query: string, type: 'ai' | 'filename') => {
    setSearching(true);
    
    try {
      if (type === 'ai') {
        const result = await searchAPI.aiSearch(query);
        setSearchResult(result);
      } else {
        const result = await documentAPI.searchByFilename(query);
        setFilenameResults(result);
      }
    } finally {
      setSearching(false);
    }
  };

  return (
    <div>
      <SearchBar onSearch={handleSearch} isLoading={searching} />
      
      {searchResult && <AIAnswer query={currentQuery} result={searchResult} />}
      
      {stats && (
        <div>
          <p>총 문서: {stats.total_documents}</p>
          <p>카테고리: {stats.categories.length}</p>
        </div>
      )}
    </div>
  );
}
```

**개발자 포인트:**
- `useQuery`: 데이터 fetching, 캐싱, 자동 리페칭
- 로딩 상태는 컴포넌트 상태로 관리 (React Query의 `isLoading`도 사용 가능)

---

### 7. `src/pages/DocumentsPage.tsx` - 문서 관리 페이지

**역할:**
- 문서 목록 표시
- 필터링 및 검색
- 페이지네이션
- 문서 삭제

```typescript
export default function DocumentsPage() {
  const [page, setPage] = useState(0);
  const [category, setCategory] = useState('');
  const [search, setSearch] = useState('');
  
  const queryClient = useQueryClient();

  // 문서 목록 조회
  const { data, isLoading } = useQuery({
    queryKey: ['documents', page, category, search],
    queryFn: () => documentAPI.list({ skip: page * 20, limit: 20, category, search }),
  });

  // 문서 삭제 (Mutation)
  const deleteMutation = useMutation({
    mutationFn: documentAPI.delete,
    onSuccess: () => {
      // 캐시 무효화 → 자동 리페치
      queryClient.invalidateQueries({ queryKey: ['documents'] });
    },
  });

  const handleDelete = async (id: number) => {
    if (window.confirm('정말 삭제하시겠습니까?')) {
      await deleteMutation.mutateAsync(id);
    }
  };

  return (
    <div>
      <input value={search} onChange={(e) => setSearch(e.target.value)} />
      <select value={category} onChange={(e) => setCategory(e.target.value)}>
        <option value="">전체 카테고리</option>
        ...
      </select>
      
      <DocumentList documents={data?.documents || []} onDelete={handleDelete} />
      
      <button onClick={() => setPage(page - 1)}>이전</button>
      <button onClick={() => setPage(page + 1)}>다음</button>
    </div>
  );
}
```

**React Query 핵심 개념:**
- `useQuery`: 데이터 읽기 (GET)
- `useMutation`: 데이터 쓰기 (POST, PUT, DELETE)
- `invalidateQueries`: 캐시 무효화하여 자동 리페치

---

## 🔄 데이터 플로우

### 문서 업로드 플로우

```
1. 사용자가 파일 선택
   ↓
2. UploadModal에서 FormData 생성
   ↓
3. documentAPI.upload() 호출
   ↓
4. [Backend] documents.router - 파일 검증
   ↓
5. [Backend] document_processor - 텍스트 추출
   ↓
6. [Backend] document_processor - 청킹
   ↓
7. [Backend] ChromaDB - 임베딩 + 저장
   ↓
8. [Backend] SQLite - 메타데이터 저장
   ↓
9. [Frontend] 성공 응답 → 문서 목록 페이지로 이동
```

### AI 검색 플로우

```
1. 사용자가 질문 입력
   ↓
2. SearchBar에서 onSearch 호출
   ↓
3. searchAPI.aiSearch() 호출
   ↓
4. [Backend] search.router - 검색 요청 수신
   ↓
5. [Backend] ai_service.generate_answer()
   ├─→ document_processor.search_similar_documents()
   │      └─→ ChromaDB: 유사도 검색 (k=5)
   ├─→ 컨텍스트 구성
   └─→ OpenAI GPT-4 호출
   ↓
6. [Backend] 답변 + 출처 반환
   ↓
7. [Frontend] AIAnswer 컴포넌트에 표시
```

---

## 🎯 핵심 개념 정리

### RAG (Retrieval-Augmented Generation)

**정의:**
검색(Retrieval)을 통해 관련 정보를 찾고, 이를 기반으로 답변을 생성(Generation)하는 기법

**장점:**
- 최신 정보 제공 가능 (학습 데이터 제한 극복)
- 환각(Hallucination) 감소
- 출처 추적 가능

**SmartDoc의 RAG 구현:**
1. **Retrieval**: ChromaDB에서 유사도 기반 검색
2. **Augmentation**: 검색된 문서를 프롬프트에 주입
3. **Generation**: GPT-4로 답변 생성

### 벡터 임베딩 (Vector Embedding)

**정의:**
텍스트를 고차원 벡터로 변환하여 의미적 유사도를 수학적으로 계산 가능하게 만드는 기법

**예시:**
- "시스템 배포" → [0.23, -0.45, 0.67, ...]
- "배포 프로세스" → [0.25, -0.43, 0.69, ...]
- 두 벡터 간 거리(Cosine Similarity) 계산 → 유사도 측정

**SmartDoc에서의 활용:**
- OpenAI의 `text-embedding-ada-002` 모델 사용
- 문서 청크와 질문을 벡터로 변환
- ChromaDB가 자동으로 유사도 계산 및 검색

### ChromaDB

**역할:**
- 벡터 저장소 (Vector Database)
- 임베딩 자동 생성 및 저장
- 유사도 검색 (Similarity Search)

**장점:**
- 로컬 설치 가능 (별도 서버 불필요)
- Python Native
- LangChain과 통합

---

## 🔍 디버깅 및 모니터링

### 백엔드 로그 확인

```bash
# 서버 실행 시 --reload 플래그로 자동 재시작
python -m uvicorn app.main:app --reload --log-level debug
```

### API 문서 활용

- http://localhost:8000/docs (Swagger UI)
- 모든 엔드포인트 테스트 가능
- 요청/응답 스키마 확인

### ChromaDB 데이터 확인

```python
# Python 인터프리터에서
from chromadb import Client
client = Client(persist_directory="./chroma_db")
collection = client.get_collection("smartdoc_documents")
print(collection.count())  # 저장된 청크 수
```

### React Query Devtools (선택사항)

```bash
npm install @tanstack/react-query-devtools
```

```typescript
// main.tsx에 추가
import { ReactQueryDevtools } from '@tanstack/react-query-devtools'

<QueryClientProvider client={queryClient}>
  <App />
  <ReactQueryDevtools initialIsOpen={false} />
</QueryClientProvider>
```

---

## 🚀 성능 최적화 팁

### 백엔드

1. **청크 크기 조정**: `config.py`의 `chunk_size`, `chunk_overlap` 튜닝
2. **검색 결과 수 조정**: `retrieval_k` 값 변경 (5 → 3으로 줄이면 속도 ↑)
3. **비동기 처리**: 문서 처리를 백그라운드 작업으로 전환 (Celery, Redis 활용)
4. **캐싱**: 자주 검색되는 질문은 Redis에 캐싱

### 프론트엔드

1. **코드 스플리팅**: React.lazy()로 페이지별 lazy loading
2. **이미지 최적화**: 아이콘 대신 SVG 사용
3. **React Query 캐싱**: staleTime, cacheTime 조정
4. **가상화**: 긴 문서 목록은 react-window로 가상화

---

## 📚 확장 아이디어

### 기능 확장

1. **다국어 지원**: i18n 라이브러리 추가
2. **사용자 인증**: JWT 기반 인증 시스템
3. **문서 버전 관리**: 같은 문서의 여러 버전 추적
4. **실시간 협업**: WebSocket으로 실시간 검색 공유
5. **음성 검색**: Speech-to-Text API 통합

### 기술 개선

1. **PostgreSQL 전환**: SQLite → PostgreSQL (프로덕션)
2. **Docker 컨테이너화**: 배포 간소화
3. **CI/CD 파이프라인**: GitHub Actions
4. **모니터링**: Sentry, Datadog
5. **테스트**: Pytest, Jest

---

## 🎓 학습 자료

### 백엔드

- [FastAPI 공식 튜토리얼](https://fastapi.tiangolo.com/tutorial/)
- [LangChain RAG 가이드](https://python.langchain.com/docs/use_cases/question_answering/)
- [OpenAI Cookbook](https://cookbook.openai.com/)

### 프론트엔드

- [React 공식 문서](https://react.dev/learn)
- [TanStack Query 가이드](https://tanstack.com/query/latest/docs/react/overview)
- [TypeScript 핸드북](https://www.typescriptlang.org/docs/handbook/intro.html)

---

**이 문서는 SmartDoc 프로젝트의 코드 구조와 핵심 개념을 설명합니다. 추가 질문이나 개선 제안은 언제든 환영합니다!**

