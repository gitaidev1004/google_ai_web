# Gemini AI Chatbot

Google Gemini API와 FastAPI, Bootstrap 5를 활용한 풀스택 챗봇 애플리케이션입니다.

---

## 📁 프로젝트 구조

```
gemini-chatbot/
├── main.py                      # FastAPI 실행 및 라우팅 설정
├── .env.example                 # 환경 변수 예시 (→ .env로 복사 후 키 입력)
├── requirements.txt             # 설치 패키지 목록
├── services/
│   ├── gemini_service.py        # Gemini 채팅 서비스 (비동기, 히스토리 관리)
│   └── vision_service.py        # 이미지/비디오 분석 서비스
├── utils/
│   └── code_analyzer.py         # 파이썬 코드 품질 분석 유틸
├── config/
│   └── ai_config.py             # 안전 설정(Safety Settings) 구성
└── templates/
    └── index.html               # 메인 채팅 화면 (Bootstrap 5 + 스트리밍 + 마크다운)
```

---

## 🚀 빠른 시작

### 1. 의존성 설치

```bash
pip install -r requirements.txt
```

### 2. API 키 설정

```bash
# .env.example을 복사하여 .env 파일 생성
cp .env.example .env
```

`.env` 파일을 열고 실제 Google API 키를 입력하세요:

```
GOOGLE_API_KEY=AIzaSy_여기에_실제_키를_입력하세요
```

> Google AI Studio(https://aistudio.google.com/)에서 API 키를 발급받을 수 있습니다.

### 3. 서버 실행

```bash
uvicorn main:app --reload
```

브라우저에서 `http://127.0.0.1:8000`으로 접속합니다.

---

## ✨ 주요 기능

| 기능 | 설명 |
|------|------|
| 💬 일반 채팅 | Gemini와 자연스러운 대화 |
| ⚡ 실시간 스트리밍 | 답변을 한 글자씩 실시간으로 표시 (SSE) |
| 🧠 대화 맥락 유지 | 슬라이딩 윈도우 방식으로 최신 20개 대화 기억 |
| 📝 마크다운 렌더링 | AI 답변의 굵게, 코드블록, 목록 등을 예쁘게 표시 |
| 🔆 코드 하이라이팅 | highlight.js로 코드 블록에 색상 적용 |
| 🛡️ 안전 설정 | 증오/위험 콘텐츠 필터링 |
| 🖼️ 이미지/비디오 분석 | 멀티모달 파일 분석 (vision_service.py) |
| 🔍 코드 리뷰 자동화 | Python 파일 품질 분석 (code_analyzer.py) |

---

## 🛠️ 주요 API 엔드포인트

| 메서드 | 경로 | 설명 |
|--------|------|------|
| GET | `/` | 채팅 메인 화면 |
| POST | `/api/chat` | 일반 채팅 요청 |
| POST | `/api/chat/stream` | 스트리밍 채팅 요청 (SSE) |

### 요청 예시 (`/api/chat`)

```json
{
  "message": "파이썬의 async/await란 무엇인가요?",
  "history": [
    { "role": "user",  "parts": [{ "text": "안녕하세요" }] },
    { "role": "model", "parts": [{ "text": "안녕하세요! 무엇을 도와드릴까요?" }] }
  ]
}
```

---

## 🔧 부가 도구 사용법

### 코드 품질 분석

```bash
python utils/code_analyzer.py main.py
```

### 이미지 분석

```bash
python services/vision_service.py image ./sample.jpg
```

### 비디오 분석

```bash
python services/vision_service.py video ./sample.mp4
```

### 안전 설정 테스트

```bash
python config/ai_config.py
```

---

## 📚 참고

- [Google AI Studio](https://aistudio.google.com/)
- [Gemini API 문서](https://ai.google.dev/docs)
- [FastAPI 공식 문서](https://fastapi.tiangolo.com/)
- [Bootstrap 5 문서](https://getbootstrap.com/docs/5.3/)
