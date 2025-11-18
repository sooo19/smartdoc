# 📄 SmartDoc - 지능형 문서 검색 시스템

SmartDoc은 AI 기반 문서 검색 및 질의응답 시스템입니다. 업로드된 문서를 분석하여 사용자의 질문에 정확한 답변을 제공합니다.

## 🎯 주요 기능

### 1. AI 기반 문서 내용 검색 (RAG)
- 업로드된 문서의 내용을 AI가 분석하여 질문에 답변
- GPT-4를 활용한 자연어 처리
- 답변의 출처가 된 문서 및 섹션 표시
- 답변 품질에 대한 피드백 시스템

### 2. 빠른 파일명 검색
- Everything 스타일의 실시간 파일명 검색
- 태그 기반 검색 지원
- 카테고리별 필터링

### 3. 문서 관리
- PDF, DOCX, TXT, Markdown, XLSX 파일 지원
- 드래그 앤 드롭 업로드
- 카테고리 및 태그 관리
- 문서 미리보기 및 삭제

### 4. 통계 및 히스토리
- 문서 통계 대시보드
- 검색 히스토리 추적
- 추천 검색어 제공

## 🏗️ 기술 스택

### Backend
- **Python 3.11+**
- **FastAPI** - 웹 프레임워크
- **LangChain** - RAG 파이프라인 구축
- **OpenAI GPT-4** - LLM 모델
- **ChromaDB** - 벡터 데이터베이스
- **SQLAlchemy** - ORM
- **SQLite** - 메타데이터 저장

### Frontend
- **React 18**
- **TypeScript**
- **Vite** - 빌드 도구
- **TailwindCSS** - 스타일링
- **React Query** - 서버 상태 관리
- **React Router** - 라우팅

## 📦 프로젝트 구조

```
smartdoc/
├── backend/                    # FastAPI 백엔드
│   ├── app/
│   │   ├── main.py            # FastAPI 앱 진입점
│   │   ├── config.py          # 설정 관리
│   │   ├── models/
│   │   │   └── database.py    # SQLAlchemy 모델
│   │   ├── routers/
│   │   │   ├── documents.py   # 문서 API
│   │   │   └── search.py      # 검색 API
│   │   └── services/
│   │       ├── document_processor.py  # 문서 처리 및 벡터화
│   │       └── ai_service.py         # AI 답변 생성
│   ├── uploads/               # 업로드된 파일 저장
│   ├── chroma_db/            # 벡터 DB 데이터
│   ├── requirements.txt       # Python 의존성
│   └── .env.example          # 환경 변수 예제
│
├── frontend/                  # React 프론트엔드
│   ├── src/
│   │   ├── components/       # 재사용 가능한 컴포넌트
│   │   │   ├── Layout.tsx
│   │   │   ├── SearchBar.tsx
│   │   │   ├── AIAnswer.tsx
│   │   │   ├── DocumentList.tsx
│   │   │   └── UploadModal.tsx
│   │   ├── pages/            # 페이지 컴포넌트
│   │   │   ├── HomePage.tsx
│   │   │   ├── DocumentsPage.tsx
│   │   │   └── UploadPage.tsx
│   │   ├── services/
│   │   │   └── api.ts        # API 클라이언트
│   │   ├── types/
│   │   │   └── index.ts      # TypeScript 타입
│   │   ├── lib/
│   │   │   └── utils.ts      # 유틸리티 함수
│   │   ├── App.tsx           # 앱 루트
│   │   └── main.tsx          # 진입점
│   ├── package.json          # Node 의존성
│   └── vite.config.ts        # Vite 설정
│
└── README.md                 # 이 파일
```

---

## 🚀 시작하기

### 사전 요구사항

다음 프로그램들이 설치되어 있어야 합니다:

1. **Python 3.11 이상**
   - [Python 공식 사이트](https://www.python.org/downloads/)에서 다운로드
   - 설치 확인: `python --version` 또는 `python3 --version`

2. **Node.js 18 이상 및 npm**
   - [Node.js 공식 사이트](https://nodejs.org/)에서 LTS 버전 다운로드
   - 설치 확인: `node --version` 및 `npm --version`

3. **OpenAI API 키**
   - [OpenAI Platform](https://platform.openai.com/api-keys)에서 API 키 발급
   - GPT-4 모델 사용 권한 필요

### 설치 및 실행

#### 1단계: 프로젝트 클론

```bash
git clone <repository-url>
cd smartdoc
```

#### 2단계: 백엔드 설정

```bash
# backend 디렉토리로 이동
cd backend

# Python 가상환경 생성 (권장)
python -m venv venv

# 가상환경 활성화
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# 의존성 패키지 설치
pip install -r requirements.txt

# 환경 변수 설정
cp .env.example .env

# .env 파일을 열고 OpenAI API 키 입력
# OPENAI_API_KEY=your_api_key_here
```

**.env 파일 설정 예시:**
```env
OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxx
DATABASE_URL=sqlite:///./smartdoc.db
UPLOAD_DIR=./uploads
CHROMA_DB_DIR=./chroma_db
APP_ENV=development
DEBUG=True
```

#### 3단계: 프론트엔드 설정

```bash
# 새 터미널을 열고 frontend 디렉토리로 이동
cd frontend

# 의존성 패키지 설치
npm install
```

#### 4단계: 서버 실행

**백엔드 서버 (터미널 1):**
```bash
cd backend
# 가상환경이 활성화되어 있는지 확인
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

서버가 실행되면 다음 주소에서 확인 가능:
- API: http://localhost:8000
- API 문서: http://localhost:8000/docs

**프론트엔드 서버 (터미널 2):**
```bash
cd frontend
npm run dev
```

서버가 실행되면:
- 프론트엔드: http://localhost:5173

---

## 👥 팀원 환경 세팅 가이드

팀원이 프로젝트를 클론한 후 진행해야 할 단계입니다.

### 1. 사전 준비

#### 필수 프로그램 설치 확인
```bash
# Python 버전 확인 (3.11 이상)
python --version

# Node.js 버전 확인 (18 이상)
node --version
npm --version

# Git 버전 확인
git --version
```

설치되지 않은 프로그램이 있다면 위의 "사전 요구사항" 섹션을 참고하여 설치하세요.

### 2. 프로젝트 클론

```bash
git clone <repository-url>
cd smartdoc
```

### 3. 백엔드 환경 세팅

```bash
cd backend

# Python 가상환경 생성
python -m venv venv

# 가상환경 활성화
# Windows (PowerShell):
.\venv\Scripts\Activate.ps1
# Windows (CMD):
venv\Scripts\activate.bat
# macOS/Linux:
source venv/bin/activate

# 의존성 설치
pip install -r requirements.txt

# 환경 변수 파일 생성
cp .env.example .env
```

### 4. OpenAI API 키 설정

`.env` 파일을 텍스트 에디터로 열고 OpenAI API 키를 입력하세요:

```env
OPENAI_API_KEY=sk-proj-your-actual-api-key-here
```

**API 키 받는 방법:**
1. https://platform.openai.com/ 접속
2. 로그인 후 상단 메뉴에서 "API keys" 클릭
3. "Create new secret key" 클릭하여 키 생성
4. 생성된 키를 복사하여 .env 파일에 붙여넣기

> ⚠️ **주의**: API 키는 절대 Git에 커밋하지 마세요! `.env` 파일은 `.gitignore`에 포함되어 있습니다.

### 5. 프론트엔드 환경 세팅

```bash
# 새 터미널을 열고
cd frontend

# 의존성 설치
npm install
```

### 6. 서버 실행 및 테스트

**터미널 1 - 백엔드:**
```bash
cd backend
source venv/bin/activate  # Windows: venv\Scripts\activate
python -m uvicorn app.main:app --reload
```

**터미널 2 - 프론트엔드:**
```bash
cd frontend
npm run dev
```

### 7. 동작 확인

- 브라우저에서 http://localhost:5173 접속
- 문서를 업로드하고 검색 테스트
- API 문서 확인: http://localhost:8000/docs

---

## 🔧 개발 환경 구조

### 백엔드 아키텍처

```
사용자 요청
    ↓
FastAPI Router (documents.py, search.py)
    ↓
Service Layer (document_processor.py, ai_service.py)
    ↓
    ├─→ SQLite (메타데이터)
    ├─→ ChromaDB (벡터 데이터)
    └─→ OpenAI API (LLM)
```

### RAG (Retrieval-Augmented Generation) 플로우

1. **문서 업로드 시:**
   - 파일 → 텍스트 추출 → 청크 분할 → 임베딩 → ChromaDB 저장

2. **검색 시:**
   - 질문 → 임베딩 → 유사 문서 검색 → LLM에 컨텍스트 제공 → 답변 생성

### 프론트엔드 구조

```
App.tsx (라우터)
    ├─→ Layout (공통 레이아웃)
    │       ├─→ HomePage (검색)
    │       ├─→ DocumentsPage (문서 관리)
    │       └─→ UploadPage (업로드)
    │
    └─→ Components (재사용 가능한 UI)
            ├─→ SearchBar
            ├─→ AIAnswer
            ├─→ DocumentList
            └─→ UploadModal
```

---

## 📝 API 엔드포인트

### 문서 API

- `POST /api/documents/upload` - 문서 업로드
- `GET /api/documents/` - 문서 목록 조회
- `GET /api/documents/{id}` - 문서 상세 조회
- `DELETE /api/documents/{id}` - 문서 삭제
- `GET /api/documents/stats` - 통계 조회
- `GET /api/documents/search/filename` - 파일명 검색

### 검색 API

- `POST /api/search/ai` - AI 기반 검색
- `GET /api/search/history` - 검색 히스토리
- `POST /api/search/feedback` - 피드백 제출
- `GET /api/search/suggestions` - 추천 검색어

자세한 API 문서는 http://localhost:8000/docs 에서 확인하세요.

---

## 🛠️ 트러블슈팅

### 백엔드 이슈

**1. `ModuleNotFoundError` 발생 시**
```bash
# 가상환경이 활성화되어 있는지 확인
# 의존성 재설치
pip install -r requirements.txt
```

**2. OpenAI API 오류**
- `.env` 파일에 API 키가 올바르게 입력되었는지 확인
- API 키에 GPT-4 사용 권한이 있는지 확인
- OpenAI 계정의 크레딧 잔액 확인

**3. 데이터베이스 오류**
```bash
# DB 파일 삭제 후 재시작
rm smartdoc.db
python -m uvicorn app.main:app --reload
```

**4. ChromaDB 오류**
```bash
# ChromaDB 디렉토리 삭제 후 재시작
rm -rf chroma_db/
python -m uvicorn app.main:app --reload
```

### 프론트엔드 이슈

**1. 패키지 설치 오류**
```bash
# node_modules 삭제 후 재설치
rm -rf node_modules package-lock.json
npm install
```

**2. CORS 오류**
- 백엔드 서버가 실행 중인지 확인
- `backend/app/config.py`의 `cors_origins` 설정 확인

**3. API 연결 오류**
- 백엔드 서버가 8000 포트에서 실행 중인지 확인
- `frontend/vite.config.ts`의 프록시 설정 확인

---

## 📚 추가 자료

### 사용된 주요 라이브러리

- [FastAPI 문서](https://fastapi.tiangolo.com/)
- [LangChain 문서](https://python.langchain.com/)
- [OpenAI API 문서](https://platform.openai.com/docs)
- [React 문서](https://react.dev/)
- [TailwindCSS 문서](https://tailwindcss.com/)

### 추천 개발 도구

- **VS Code** - 코드 에디터
  - 추천 확장: Python, ESLint, Prettier, Tailwind CSS IntelliSense
- **Postman** - API 테스트
- **DB Browser for SQLite** - DB 뷰어

---

## 🤝 기여 가이드

1. 새 기능 개발 전 이슈 생성
2. 기능별로 브랜치 생성 (`feature/new-feature`)
3. 코드 작성 후 Pull Request
4. 코드 리뷰 후 메인 브랜치에 머지

---

## 📄 라이선스

이 프로젝트는 MIT 라이선스 하에 있습니다.

---

## 💬 문의

프로젝트 관련 문의사항이 있으시면 이슈를 생성해주세요.

---

**Happy Coding! 🚀**

