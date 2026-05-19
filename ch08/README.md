# 🎬 AI Multimedia Creative Studio

Nano Banana (Imagen) · Gemini TTS · Lyria RealTime · Veo 3.1을 통합한 멀티미디어 생성 플랫폼입니다.

---

## 📁 프로젝트 구조

```
creative-studio/
├── app/
│   ├── api/
│   │   ├── generation.py          # 콘텐츠 생성 REST API
│   │   ├── music.py               # Lyria BGM 스트리밍
│   │   └── websocket_endpoint.py  # 실시간 진행률 WebSocket
│   ├── core/
│   │   ├── ai_client.py           # Gemini 클라이언트 팩토리
│   │   ├── config.py              # 환경 변수 설정
│   │   ├── pipeline.py            # 비동기 멀티모달 파이프라인
│   │   └── retry_handler.py       # 지수 백오프 재시도 로직
│   ├── models/
│   │   ├── database.py            # SQLAlchemy 세션 관리
│   │   └── project.py             # Project DB 모델
│   ├── services/
│   │   ├── image_service.py       # Nano Banana 이미지 생성·편집
│   │   ├── tts_service.py         # Gemini TTS 음성 합성
│   │   ├── music_service.py       # Lyria BGM 생성
│   │   ├── video_gen_service.py   # Veo 비디오 생성
│   │   ├── video_processor.py     # MoviePy 최종 합성
│   │   ├── storage_service.py     # GCS 업로드
│   │   └── cache_service.py       # Redis/메모리 캐시
│   └── main.py                    # FastAPI 앱 진입점
├── static/
│   ├── js/ws_handler.js           # 프론트엔드 WebSocket 핸들러
│   ├── uploads/                   # 사용자 업로드 파일
│   └── outputs/                   # AI 생성 결과물
├── templates/
│   └── dashboard.html             # Bootstrap 5 대시보드 UI
├── run.py                         # 실행 진입점
├── requirements.txt
└── .env.example
```

---

## ⚡ 빠른 시작

### 1. 환경 설정

```bash
# Python 3.12 가상환경 생성
python3.12 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 의존성 설치
pip install -r requirements.txt

# FFmpeg 설치 (Ubuntu/Debian)
sudo apt update && sudo apt install ffmpeg -y
# macOS: brew install ffmpeg
# Windows: https://ffmpeg.org/download.html
```

### 2. API 키 설정

```bash
cp .env.example .env
# .env 파일을 열어 GOOGLE_API_KEY 등을 입력하세요
```

```env
GOOGLE_API_KEY=your_gemini_api_key_here
GCP_PROJECT_ID=your_project_id          # GCS 사용 시 필요
GCS_BUCKET_NAME=your_bucket_name        # GCS 사용 시 필요
DATABASE_URL=postgresql://user:pw@localhost/creative_db   # PostgreSQL 사용 시
```

### 3. (선택) PostgreSQL 실행

```bash
docker run --name creative-db \
  -e POSTGRES_PASSWORD=password123 \
  -p 5432:5432 -d postgres
```

### 4. 서버 실행

```bash
python run.py
# 또는
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

브라우저에서 `http://localhost:8000` 접속

---

## 🔑 Google API 키 발급

1. [Google AI Studio](https://aistudio.google.com/) 접속
2. **Get API Key** 클릭 후 키 복사
3. `.env` 파일의 `GOOGLE_API_KEY=` 뒤에 붙여넣기

---

## 🛠️ 주요 API 엔드포인트

| 메서드 | 경로 | 설명 |
|--------|------|------|
| `GET`  | `/` | 대시보드 UI |
| `POST` | `/api/generate/{project_id}` | 전체 파이프라인 실행 |
| `POST` | `/api/generate/image` | 이미지 단독 생성 |
| `POST` | `/api/generate/speech` | 음성 단독 생성 |
| `POST` | `/api/edit/inpaint` | 인페인팅 편집 |
| `GET`  | `/api/stream-music?theme=...` | BGM 스트리밍 |
| `WS`   | `/ws/progress/{project_id}` | 실시간 진행률 |
| `GET`  | `/health` | 서버 상태 확인 |

---

## 📌 사용된 모델

| 기능 | 모델 |
|------|------|
| 이미지 생성 (Nano Banana) | `imagen-3.0-generate-002` |
| 이미지 편집 | `imagen-3.0-capability-001` |
| 이미지 합성 | `gemini-2.5-flash` |
| 일관성 생성 (Pro) | `gemini-3-pro-image-preview` |
| 음성 합성 (TTS) | `gemini-2.5-pro-preview-tts` |
| 배경음악 (Lyria) | `lyria-realtime-preview` |
| 비디오 생성 (Veo) | `veo-3.0-generate-preview` |

> ⚠️ 모델명은 Google의 API 출시 일정에 따라 변경될 수 있습니다.
> 최신 모델명은 [Google AI 문서](https://ai.google.dev/)를 확인하세요.

---

## 🧩 기능별 서비스 모듈

### 이미지 (`app/services/image_service.py`)
- `generate_custom_image(prompt, ratio)` – Nano Banana 기본 생성
- `edit_image_part(original, mask, prompt)` – 인페인팅
- `compose_images(subject, background, prompt)` – 멀티이미지 합성
- `generate_styled_image(style_ref, prompt)` – 스타일 변환
- `generate_consistent_subject(ref, prompt)` – 일관성 유지 생성

### 오디오 (`app/services/tts_service.py`)
- `generate_speech(text, voice_style)` – TTS 음성 합성
- `generate_speech_async(...)` – 비동기 래퍼

### 음악 (`app/services/music_service.py`)
- `create_bgm_stream(theme)` – Lyria 스트리밍
- `generate_bgm_file(theme)` – 파일 저장 방식

### 비디오 (`app/services/video_gen_service.py`)
- `generate_cinematic_video(prompt)` – T2V 생성
- `extend_video_clip(base_id, prompt)` – 장면 확장
- `create_transition_video(first, last, prompt)` – 전환 영상

### 합성 (`app/services/video_processor.py`)
- `create_final_video(video, narration, bgm, name)` – 최종 MP4 합성

---

## 📄 라이선스

MIT License
