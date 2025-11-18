# 📘 SmartDoc API 가이드

SmartDoc의 모든 API 엔드포인트에 대한 상세 가이드입니다.

---

## 📑 목차

- [시작하기](#시작하기)
- [인증 및 설정](#인증-및-설정)
- [기본 정보](#기본-정보)
- [API 엔드포인트](#api-엔드포인트)
  - [헬스 체크](#헬스-체크)
  - [문서 관리](#문서-관리)
  - [검색](#검색)
- [에러 처리](#에러-처리)
- [코드 예시](#코드-예시)
- [사용 시나리오](#사용-시나리오)

---

## 🚀 시작하기

### **Base URL**
```
개발 환경: http://localhost:8000
프로덕션: https://your-domain.com
```

### **API 문서 (Swagger UI)**
```
http://localhost:8000/docs
```

### **필수 요구사항**
- OpenAI API 키 (AI 검색 및 문서 업로드 기능)
- Python 3.11+
- Node.js 18+ (프론트엔드)

---

## 🔑 인증 및 설정

### **환경 변수 설정**

`.env` 파일:
```env
OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxx
DATABASE_URL=sqlite:///./smartdoc.db
UPLOAD_DIR=./uploads
CHROMA_DB_DIR=./chroma_db
```

### **CORS 설정**

허용된 출처:
- `http://localhost:5173` (Vite 개발 서버)
- `http://localhost:3000`

---

## ℹ️ 기본 정보

### **Content Types**

- **요청**: `application/json` 또는 `multipart/form-data` (파일 업로드)
- **응답**: `application/json`

### **HTTP 상태 코드**

| 코드 | 의미 | 설명 |
|------|------|------|
| 200 | OK | 요청 성공 |
| 400 | Bad Request | 잘못된 요청 (파라미터 오류 등) |
| 404 | Not Found | 리소스를 찾을 수 없음 |
| 500 | Internal Server Error | 서버 오류 |

---

## 📋 API 엔드포인트

---

## 헬스 체크

### `GET /`

**설명**: 루트 엔드포인트, API 환영 메시지

**요청**:
```bash
curl http://localhost:8000/
```

**응답**:
```json
{
  "message": "SmartDoc API에 오신 것을 환영합니다!",
  "version": "1.0.0",
  "docs": "/docs",
  "status": "running"
}
```

---

### `GET /api/health`

**설명**: 서버 상태 및 설정 확인

**요청**:
```bash
curl http://localhost:8000/api/health
```

**응답**:
```json
{
  "status": "healthy",
  "environment": "development",
  "openai_configured": false
}
```

**필드 설명**:
- `status`: 서버 상태 (`healthy` / `unhealthy`)
- `environment`: 실행 환경 (`development` / `production`)
- `openai_configured`: OpenAI API 키 설정 여부

**사용 사례**:
- 서버 모니터링
- 배포 후 정상 작동 확인
- OpenAI API 키 설정 확인

---

## 문서 관리

### `POST /api/documents/upload`

**설명**: 문서 업로드 및 AI 처리 (벡터화)

**요청**:
```bash
curl -X POST http://localhost:8000/api/documents/upload \
  -F "file=@/path/to/document.pdf" \
  -F "category=운영" \
  -F "tags=PLM,매뉴얼,2024"
```

**파라미터**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| file | File | ✅ | 업로드할 파일 |
| category | String | ❌ | 카테고리 (기본값: "기타") |
| tags | String | ❌ | 쉼표로 구분된 태그 |

**지원 파일 형식**:
- PDF (`.pdf`)
- Word (`.docx`, `.doc`)
- Text (`.txt`)
- Markdown (`.md`)
- Excel (`.xlsx`, `.xls`)

**파일 크기 제한**: 10MB

**응답 (성공)**:
```json
{
  "message": "문서가 성공적으로 업로드되었습니다.",
  "document": {
    "id": 1,
    "filename": "시스템_운영_매뉴얼.pdf",
    "file_type": "pdf",
    "file_size": 2458624,
    "category": "운영",
    "tags": "PLM,매뉴얼,2024",
    "chunks_created": 15,
    "status": "success"
  }
}
```

**응답 (실패)**:
```json
{
  "detail": "OpenAI API 키가 설정되지 않았습니다. .env 파일에 OPENAI_API_KEY를 설정해주세요."
}
```

**처리 과정**:
1. 파일 저장 → `uploads/` 디렉토리
2. 텍스트 추출 → PDF, DOCX 등에서 텍스트 추출
3. 청킹 → 1000자 단위로 분할 (200자 오버랩)
4. 벡터화 → OpenAI Embeddings API 호출
5. 저장 → ChromaDB (벡터), SQLite (메타데이터)

---

### `GET /api/documents/`

**설명**: 문서 목록 조회 (페이지네이션, 필터링)

**요청**:
```bash
# 기본 조회
curl http://localhost:8000/api/documents/

# 페이지네이션
curl "http://localhost:8000/api/documents/?skip=0&limit=20"

# 카테고리 필터
curl "http://localhost:8000/api/documents/?category=운영"

# 검색
curl "http://localhost:8000/api/documents/?search=매뉴얼"

# 복합 필터
curl "http://localhost:8000/api/documents/?category=운영&search=PLM&skip=0&limit=10"
```

**쿼리 파라미터**:

| 이름 | 타입 | 기본값 | 설명 |
|------|------|--------|------|
| skip | Integer | 0 | 건너뛸 문서 수 |
| limit | Integer | 20 | 반환할 문서 수 (최대 100) |
| category | String | - | 카테고리 필터 |
| search | String | - | 파일명 또는 태그 검색 |

**응답**:
```json
{
  "total": 45,
  "skip": 0,
  "limit": 20,
  "documents": [
    {
      "id": 1,
      "filename": "시스템_운영_매뉴얼_v2.3.pdf",
      "file_type": "pdf",
      "file_size": 2458624,
      "category": "운영",
      "tags": ["PLM", "매뉴얼", "2024"],
      "upload_date": "2024-11-18T14:30:00",
      "status": "processed"
    },
    {
      "id": 2,
      "filename": "PLM_가이드.docx",
      "file_type": "docx",
      "file_size": 1234567,
      "category": "운영",
      "tags": ["PLM", "가이드"],
      "upload_date": "2024-11-17T10:20:00",
      "status": "processed"
    }
  ]
}
```

---

### `GET /api/documents/{id}`

**설명**: 특정 문서 상세 정보 조회

**요청**:
```bash
curl http://localhost:8000/api/documents/1
```

**응답**:
```json
{
  "id": 1,
  "filename": "시스템_운영_매뉴얼_v2.3.pdf",
  "file_type": "pdf",
  "file_size": 2458624,
  "category": "운영",
  "tags": ["PLM", "매뉴얼", "2024"],
  "upload_date": "2024-11-18T14:30:00",
  "status": "processed"
}
```

**에러 (404)**:
```json
{
  "detail": "문서를 찾을 수 없습니다."
}
```

---

### `DELETE /api/documents/{id}`

**설명**: 문서 삭제 (파일 및 DB 레코드)

**요청**:
```bash
curl -X DELETE http://localhost:8000/api/documents/1
```

**응답**:
```json
{
  "message": "문서가 성공적으로 삭제되었습니다."
}
```

**에러 (404)**:
```json
{
  "detail": "문서를 찾을 수 없습니다."
}
```

---

### `GET /api/documents/stats`

**설명**: 문서 통계 정보

**요청**:
```bash
curl http://localhost:8000/api/documents/stats
```

**응답**:
```json
{
  "total_documents": 45,
  "categories": [
    {
      "name": "운영",
      "count": 20
    },
    {
      "name": "개발",
      "count": 15
    },
    {
      "name": "프로세스",
      "count": 10
    }
  ],
  "file_types": [
    {
      "type": "pdf",
      "count": 25
    },
    {
      "type": "docx",
      "count": 15
    },
    {
      "type": "xlsx",
      "count": 5
    }
  ]
}
```

---

### `GET /api/documents/search/filename`

**설명**: 파일명으로 빠른 검색 (Everything 스타일)

**요청**:
```bash
curl "http://localhost:8000/api/documents/search/filename?query=운영"
```

**쿼리 파라미터**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| query | String | ✅ | 검색할 파일명 (최소 1자) |

**응답**:
```json
{
  "query": "운영",
  "count": 3,
  "documents": [
    {
      "id": 1,
      "filename": "시스템_운영_매뉴얼_v2.3.pdf",
      "file_type": "pdf",
      "file_size": 2458624,
      "category": "운영",
      "tags": ["PLM", "매뉴얼"],
      "upload_date": "2024-11-18T14:30:00"
    },
    {
      "id": 5,
      "filename": "운영_이관_절차서.docx",
      "file_type": "docx",
      "file_size": 890123,
      "category": "프로세스",
      "tags": ["운영", "이관"],
      "upload_date": "2024-11-15T09:00:00"
    }
  ]
}
```

**검색 대상**:
- 파일명 (대소문자 구분 없음)
- 태그

---

## 검색

### `POST /api/search/ai`

**설명**: AI 기반 문서 내용 검색 (RAG)

**요청**:
```bash
curl -X POST http://localhost:8000/api/search/ai \
  -H "Content-Type: application/json" \
  -d '{
    "query": "시스템 배포 프로세스는?",
    "search_type": "ai"
  }'
```

**요청 Body**:
```json
{
  "query": "시스템 배포 프로세스는?",
  "search_type": "ai"
}
```

**파라미터**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| query | String | ✅ | 검색 질문 |
| search_type | String | ❌ | "ai" (기본값) |

**응답 (성공)**:
```json
{
  "answer": "시스템 배포 프로세스를 안내드리겠습니다.\n\n1. 소스코드 커밋 및 푸시\n   - Git 저장소에 변경사항 커밋\n\n2. Jenkins 빌드 및 배포\n   - Jenkins에서 빌드 job 실행\n   - 개발서버로 자동 배포\n\n3. 서버 재기동\n   - 개발서버 (IP: 192.168.1.100) 접속\n   - 애플리케이션 재시작\n\n4. 동작 확인 및 테스트\n   - 주요 기능 정상 작동 확인",
  "sources": [
    {
      "filename": "시스템_운영_매뉴얼_v2.3.pdf",
      "category": "운영",
      "chunks": [
        {
          "content": "시스템 배포는 다음과 같은 순서로 진행됩니다. 먼저 소스코드를 Git 저장소에 커밋하고...",
          "similarity_score": 0.92
        }
      ]
    },
    {
      "filename": "배포_프로세스_가이드.docx",
      "category": "개발",
      "chunks": [
        {
          "content": "Jenkins를 통한 자동 배포 설정 방법입니다...",
          "similarity_score": 0.87
        }
      ]
    }
  ],
  "success": true
}
```

**응답 (API 키 없음)**:
```json
{
  "answer": "⚠️ OpenAI API 키가 설정되지 않았습니다.\n\n.env 파일에 OPENAI_API_KEY를 설정해주세요.\n\nAPI 키는 https://platform.openai.com/api-keys 에서 발급받을 수 있습니다.",
  "sources": [],
  "success": false
}
```

**응답 (문서 없음)**:
```json
{
  "answer": "죄송합니다. 관련된 문서를 찾을 수 없습니다. 문서를 먼저 업로드해주세요.",
  "sources": [],
  "success": false
}
```

**처리 과정**:
1. 질문을 벡터로 변환 (OpenAI Embeddings)
2. ChromaDB에서 유사 문서 검색 (Top 5)
3. 검색된 문서를 컨텍스트로 GPT-4에 전달
4. GPT-4가 문서 기반 답변 생성
5. 출처 문서 정보와 함께 반환

---

### `GET /api/search/history`

**설명**: 검색 히스토리 조회

**요청**:
```bash
# 최근 10개
curl http://localhost:8000/api/search/history

# 최근 50개
curl "http://localhost:8000/api/search/history?limit=50"
```

**쿼리 파라미터**:

| 이름 | 타입 | 기본값 | 설명 |
|------|------|--------|------|
| limit | Integer | 10 | 반환할 히스토리 수 (최대 50) |

**응답**:
```json
{
  "history": [
    {
      "id": 15,
      "query": "시스템 배포 프로세스는?",
      "search_type": "ai_search",
      "result_count": 3,
      "search_date": "2024-11-18T15:30:00"
    },
    {
      "id": 14,
      "query": "장애 발생 시 조치 방법",
      "search_type": "ai_search",
      "result_count": 5,
      "search_date": "2024-11-18T14:20:00"
    }
  ]
}
```

---

### `POST /api/search/feedback`

**설명**: AI 답변에 대한 피드백 제출

**요청**:
```bash
curl -X POST http://localhost:8000/api/search/feedback \
  -H "Content-Type: application/json" \
  -d '{
    "query": "시스템 배포 프로세스는?",
    "answer": "시스템 배포 프로세스를 안내드리겠습니다...",
    "rating": 1,
    "comment": "도움이 많이 되었습니다!"
  }'
```

**요청 Body**:
```json
{
  "query": "시스템 배포 프로세스는?",
  "answer": "시스템 배포 프로세스를 안내드리겠습니다...",
  "rating": 1,
  "comment": "도움이 많이 되었습니다!"
}
```

**파라미터**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| query | String | ✅ | 원래 질문 |
| answer | String | ✅ | AI 답변 |
| rating | Integer | ✅ | 평가 (1: 좋아요, -1: 싫어요) |
| comment | String | ❌ | 추가 코멘트 |

**응답**:
```json
{
  "message": "피드백이 제출되었습니다. 감사합니다!"
}
```

---

### `GET /api/search/suggestions`

**설명**: 추천 검색어 조회 (인기 검색어 기반)

**요청**:
```bash
curl http://localhost:8000/api/search/suggestions
```

**응답**:
```json
{
  "suggestions": [
    "시스템 배포 프로세스는?",
    "장애 발생 시 조치 방법은?",
    "운영 이관 절차 알려줘",
    "시스템 백업 방법은?",
    "로그 확인 방법 알려줘"
  ]
}
```

**로직**:
- 최근 검색 중 많이 검색된 질문 (AI 검색만)
- 부족하면 기본 추천 질문으로 채움

---

## ⚠️ 에러 처리

### **공통 에러 형식**

```json
{
  "detail": "에러 메시지"
}
```

### **주요 에러 코드**

| HTTP 코드 | 상황 | 해결 방법 |
|-----------|------|----------|
| 400 | 파일 크기 초과 (10MB) | 파일 크기 줄이기 |
| 400 | 지원하지 않는 파일 형식 | PDF, DOCX, TXT 등 사용 |
| 404 | 문서를 찾을 수 없음 | 올바른 문서 ID 확인 |
| 500 | OpenAI API 키 오류 | .env 파일 확인 |
| 500 | 서버 오류 | 로그 확인 후 재시작 |

### **에러 예시**

**1. 파일 크기 초과**
```json
{
  "detail": "파일 크기는 10MB 이하여야 합니다."
}
```

**2. 지원하지 않는 파일 형식**
```json
{
  "detail": "지원하지 않는 파일 형식입니다. 지원 형식: .pdf, .docx, .txt, .md, .xlsx"
}
```

**3. OpenAI API 키 오류**
```json
{
  "detail": "OpenAI API 키가 설정되지 않았습니다. .env 파일에 OPENAI_API_KEY를 설정해주세요."
}
```

---

## 💻 코드 예시

### **JavaScript (Fetch API)**

```javascript
// 1. 헬스 체크
async function checkHealth() {
  const response = await fetch('http://localhost:8000/api/health');
  const data = await response.json();
  console.log('서버 상태:', data);
}

// 2. 문서 업로드
async function uploadDocument(file, category, tags) {
  const formData = new FormData();
  formData.append('file', file);
  formData.append('category', category);
  formData.append('tags', tags);
  
  const response = await fetch('http://localhost:8000/api/documents/upload', {
    method: 'POST',
    body: formData
  });
  
  const data = await response.json();
  console.log('업로드 결과:', data);
}

// 3. AI 검색
async function aiSearch(query) {
  const response = await fetch('http://localhost:8000/api/search/ai', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({
      query: query,
      search_type: 'ai'
    })
  });
  
  const data = await response.json();
  console.log('AI 답변:', data.answer);
  console.log('출처:', data.sources);
}

// 4. 문서 목록 조회
async function getDocuments(skip = 0, limit = 20, category = '') {
  const params = new URLSearchParams({
    skip: skip,
    limit: limit,
    ...(category && { category: category })
  });
  
  const response = await fetch(`http://localhost:8000/api/documents/?${params}`);
  const data = await response.json();
  console.log('문서 목록:', data.documents);
}

// 5. 파일명 검색
async function searchByFilename(query) {
  const response = await fetch(
    `http://localhost:8000/api/documents/search/filename?query=${encodeURIComponent(query)}`
  );
  const data = await response.json();
  console.log(`"${query}" 검색 결과:`, data.documents);
}
```

---

### **Python (requests)**

```python
import requests

BASE_URL = "http://localhost:8000"

# 1. 헬스 체크
def check_health():
    response = requests.get(f"{BASE_URL}/api/health")
    print("서버 상태:", response.json())

# 2. 문서 업로드
def upload_document(file_path, category="기타", tags=""):
    with open(file_path, 'rb') as f:
        files = {'file': f}
        data = {
            'category': category,
            'tags': tags
        }
        response = requests.post(
            f"{BASE_URL}/api/documents/upload",
            files=files,
            data=data
        )
        print("업로드 결과:", response.json())

# 3. AI 검색
def ai_search(query):
    response = requests.post(
        f"{BASE_URL}/api/search/ai",
        json={
            "query": query,
            "search_type": "ai"
        }
    )
    data = response.json()
    print("AI 답변:", data['answer'])
    print("출처:", data['sources'])

# 4. 문서 목록 조회
def get_documents(skip=0, limit=20, category=None):
    params = {
        'skip': skip,
        'limit': limit
    }
    if category:
        params['category'] = category
    
    response = requests.get(
        f"{BASE_URL}/api/documents/",
        params=params
    )
    data = response.json()
    print(f"총 {data['total']}개 문서")
    for doc in data['documents']:
        print(f"- {doc['filename']}")

# 5. 문서 삭제
def delete_document(document_id):
    response = requests.delete(f"{BASE_URL}/api/documents/{document_id}")
    print(response.json())

# 사용 예시
if __name__ == "__main__":
    check_health()
    # upload_document("manual.pdf", category="운영", tags="PLM,매뉴얼")
    # ai_search("시스템 배포 프로세스는?")
    # get_documents(category="운영")
```

---

### **cURL**

```bash
# 1. 헬스 체크
curl http://localhost:8000/api/health

# 2. 문서 업로드
curl -X POST http://localhost:8000/api/documents/upload \
  -F "file=@manual.pdf" \
  -F "category=운영" \
  -F "tags=PLM,매뉴얼"

# 3. AI 검색
curl -X POST http://localhost:8000/api/search/ai \
  -H "Content-Type: application/json" \
  -d '{"query": "시스템 배포 프로세스는?"}'

# 4. 문서 목록 (JSON 예쁘게 보기)
curl http://localhost:8000/api/documents/ | python -m json.tool

# 5. 카테고리별 문서 조회
curl "http://localhost:8000/api/documents/?category=운영"

# 6. 파일명 검색
curl "http://localhost:8000/api/documents/search/filename?query=운영"

# 7. 문서 삭제
curl -X DELETE http://localhost:8000/api/documents/1

# 8. 통계 조회
curl http://localhost:8000/api/documents/stats
```

---

## 🎯 사용 시나리오

### **시나리오 1: 신규 문서 업로드 및 검색**

```bash
# 1. 서버 상태 확인
curl http://localhost:8000/api/health

# 2. 문서 업로드
curl -X POST http://localhost:8000/api/documents/upload \
  -F "file=@시스템_운영_매뉴얼.pdf" \
  -F "category=운영" \
  -F "tags=PLM,운영,매뉴얼"

# 3. 업로드 확인
curl http://localhost:8000/api/documents/stats

# 4. AI 검색 테스트
curl -X POST http://localhost:8000/api/search/ai \
  -H "Content-Type: application/json" \
  -d '{"query": "시스템 재기동 방법은?"}'
```

---

### **시나리오 2: 문서 검색 및 관리**

```bash
# 1. 전체 문서 목록
curl http://localhost:8000/api/documents/

# 2. "운영" 카테고리만
curl "http://localhost:8000/api/documents/?category=운영"

# 3. 파일명에 "매뉴얼" 포함된 문서
curl "http://localhost:8000/api/documents/search/filename?query=매뉴얼"

# 4. 특정 문서 상세 정보
curl http://localhost:8000/api/documents/1

# 5. 문서 삭제
curl -X DELETE http://localhost:8000/api/documents/1
```

---

### **시나리오 3: AI 검색 및 피드백**

```bash
# 1. AI 검색
curl -X POST http://localhost:8000/api/search/ai \
  -H "Content-Type: application/json" \
  -d '{"query": "장애 발생 시 조치 방법은?"}' \
  > search_result.json

# 2. 결과 확인
cat search_result.json | python -m json.tool

# 3. 좋은 답변이었다면 피드백
curl -X POST http://localhost:8000/api/search/feedback \
  -H "Content-Type: application/json" \
  -d '{
    "query": "장애 발생 시 조치 방법은?",
    "answer": "답변 내용...",
    "rating": 1,
    "comment": "명확한 답변 감사합니다!"
  }'

# 4. 검색 히스토리 확인
curl http://localhost:8000/api/search/history
```

---

### **시나리오 4: 대량 문서 업로드 (스크립트)**

```bash
#!/bin/bash
# bulk_upload.sh

CATEGORY="운영"
FILES_DIR="/path/to/documents"

for file in "$FILES_DIR"/*.pdf; do
  filename=$(basename "$file")
  echo "업로드 중: $filename"
  
  curl -X POST http://localhost:8000/api/documents/upload \
    -F "file=@$file" \
    -F "category=$CATEGORY" \
    -F "tags=자동업로드,$(date +%Y%m%d)"
  
  echo ""
  sleep 2  # API 호출 간격
done

echo "✅ 업로드 완료!"
curl http://localhost:8000/api/documents/stats
```

---

## 📊 응답 시간 가이드

| API | 평균 응답 시간 | 설명 |
|-----|---------------|------|
| `/api/health` | < 100ms | 즉시 응답 |
| `/api/documents/` | < 200ms | DB 조회 |
| `/api/documents/upload` | 5-30초 | 파일 크기 및 OpenAI API 속도에 따라 다름 |
| `/api/search/ai` | 3-10초 | 벡터 검색 + GPT-4 호출 |
| `/api/search/filename` | < 200ms | 간단한 DB 검색 |

---

## 🔒 보안 고려사항

### **1. API 키 관리**
- ✅ `.env` 파일에 저장 (Git에 커밋 금지)
- ✅ 환경 변수로 관리
- ❌ 코드에 하드코딩 금지

### **2. 파일 업로드 제한**
- ✅ 파일 크기 제한 (10MB)
- ✅ 파일 형식 검증
- ✅ 파일명 보안 처리 (UUID 사용)

### **3. 향후 추가 예정**
- JWT 기반 인증
- Rate Limiting
- 사용자별 권한 관리

---

## 🆘 문제 해결

### **"Connection refused" 오류**
```bash
# 서버가 실행 중인지 확인
lsof -i :8000

# 서버 재시작
cd backend
source venv/bin/activate
python -m uvicorn app.main:app --reload
```

### **"OpenAI API 키 오류"**
```bash
# .env 파일 확인
cat backend/.env | grep OPENAI_API_KEY

# API 키 설정
echo "OPENAI_API_KEY=sk-proj-xxxxx" > backend/.env
```

### **"문서 업로드 실패"**
1. 파일 크기 확인 (10MB 이하)
2. 파일 형식 확인 (PDF, DOCX 등)
3. OpenAI API 키 설정 확인
4. 서버 로그 확인: `tail -f backend/server.log`

---

## 📚 추가 리소스

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc (대체 API 문서)
- **GitHub**: https://github.com/sooo19/smartdoc
- **README**: 프로젝트 루트의 README.md
- **아키텍처 문서**: ARCHITECTURE.md

---

## 📮 피드백 및 문의

API 관련 문의사항이나 개선 제안은 GitHub Issues에 등록해주세요.

---

**Happy Coding! 🚀**

