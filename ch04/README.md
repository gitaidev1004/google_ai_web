# 4장 오디오 생성형 AI 서비스 개발 - 실습 소스 코드

> 교재 **「AI 머신러닝 풀 스택 웹 서비스 개발」** 4장 실습 코드 모음

---

## 📁 프로젝트 구조

```
ch4_code/
├── gemini_tts_app/         # 4.1 Gemini TTS FastAPI 웹 앱
│   ├── main.py
│   ├── requirements.txt
│   ├── .env.example
│   └── templates/
│       └── index.html
│
├── lyria_app/              # 4.2 Lyria Real Time WebSocket 스트리밍
│   ├── main.py
│   ├── requirements.txt
│   ├── .env.example
│   └── templates/
│       └── index.html
│
├── lyria3_app/             # 4.3 Lyria 3 고품질 음악 생성
│   ├── main.py
│   ├── requirements.txt
│   ├── .env.example
│   ├── services/
│   │   ├── __init__.py
│   │   └── music_service.py
│   └── templates/
│       └── index.html
│
├── security/               # 4.4 보안 및 윤리 모듈
│   ├── audio_verifier.py   # 딥페이크 오디오 탐지
│   ├── safe_tts_service.py # 안전 필터 적용 TTS
│   ├── debug_utils.py      # API 디버깅 유틸리티
│   └── requirements.txt
│
├── audiobook_app/          # 부록E 스마트 오디오북 생성기
│   ├── main.py
│   ├── requirements.txt
│   ├── services/
│   │   ├── __init__.py
│   │   └── mood_analyzer.py
│   └── templates/
│       └── index.html
│
├── requirements_all.txt    # 전체 통합 패키지
├── .gitignore
└── README.md
```

---

## 🚀 빠른 시작

### 1단계: Python 가상환경 생성 및 활성화

```bash
# 가상환경 생성
python -m venv audio_ai_env

# 활성화 (macOS/Linux)
source audio_ai_env/bin/activate

# 활성화 (Windows)
audio_ai_env\Scripts\activate
```

### 2단계: API 키 발급

1. [Google AI Studio](https://aistudio.google.com) 접속
2. **Get API Key → Create API Key** 클릭
3. 발급된 키를 각 프로젝트의 `.env` 파일에 입력

### 3단계: 패키지 설치

```bash
# 전체 패키지 한 번에 설치
pip install -r requirements_all.txt

# 또는 프로젝트별 설치
cd gemini_tts_app
pip install -r requirements.txt
```

---

## 📦 프로젝트별 실행 방법

### 4.1 Gemini TTS 웹 앱

```bash
cd gemini_tts_app
cp .env.example .env          # API 키 입력
uvicorn main:app --reload
# → http://127.0.0.1:8000
```

**기능:**
- 텍스트 → WAV 음성 변환
- 8가지 목소리 선택 (Kore, Gabe, June, Anna 등)
- 8가지 감정 지시어 (명랑하게, 부드럽게, 드라마틱하게 등)
- 브라우저 내 재생 및 WAV 다운로드

---

### 4.2 Lyria Real Time 스트리밍

```bash
cd lyria_app
cp .env.example .env
uvicorn main:app --reload
# → http://127.0.0.1:8000
```

**기능:**
- WebSocket 기반 실시간 오디오 스트리밍
- 스트리밍 중 프롬프트 실시간 변경
- BPM 슬라이더 제어
- 장르 프리셋 (Techno, Jazz, Lo-Fi, Epic 등)
- 수신 청크 수 및 데이터 크기 실시간 표시

> ⚠️ 현재 더미 데이터로 동작합니다.  
> 실제 Lyria API 출시 후 `main.py`의 `# [시뮬레이션]` 부분을 교체하세요.

---

### 4.3 Lyria 3 음악 생성기

```bash
cd lyria3_app
cp .env.example .env
uvicorn main:app --reload
# → http://127.0.0.1:8000
```

**기능:**
- 자연어 프롬프트로 음악 생성
- 8가지 장르 프리셋 버튼
- BPM, 조성(Key), 장/단조 설정
- 악기, 분위기, 제외 요소 고급 설정
- 생성된 WAV 파일 다운로드

**서비스 클래스 단독 실행:**
```bash
python lyria3_app/services/music_service.py
```

---

### 4.4 보안 모듈

```bash
cd security
cp ../.env.example .env       # API 키 입력
pip install -r requirements.txt

# 딥페이크 탐지
python audio_verifier.py sample.wav

# 안전 TTS 서비스 테스트
python safe_tts_service.py

# API 연결 확인
python debug_utils.py
```

---

### 부록E 스마트 오디오북 생성기

```bash
cd audiobook_app
cp ../.env.example .env
uvicorn main:app --reload
# → http://127.0.0.1:8000
```

**기능:**
- .txt 파일 업로드
- Gemini로 텍스트 분위기 자동 분석 (adventure/romance/mystery 등)
- 분위기에 맞는 배경음악 테마 추천
- TTS 나레이션 WAV 자동 생성
- 최근 생성 파일 목록

---

## 🔑 API 키 관리

```bash
# .env 파일 예시
GOOGLE_API_KEY=AIzaSy_여기에_실제_키를_입력하세요
GEMINI_API_KEY=AIzaSy_여기에_실제_키를_입력하세요
```

> **.env 파일은 절대 Git에 커밋하지 마세요!**  
> `.gitignore`에 이미 포함되어 있습니다.

---

## 🛠️ API 엔드포인트 요약

| 앱 | 메서드 | 경로 | 설명 |
|---|---|---|---|
| gemini_tts_app | GET | `/` | 메인 페이지 |
| gemini_tts_app | POST | `/tts` | TTS 처리 |
| gemini_tts_app | GET | `/audio` | WAV 스트리밍 |
| lyria_app | GET | `/` | 메인 페이지 |
| lyria_app | WS | `/ws/music` | 음악 스트리밍 |
| lyria3_app | GET | `/` | 메인 페이지 |
| lyria3_app | POST | `/generate` | 음악 생성 |
| lyria3_app | GET | `/download/{file}` | 다운로드 |
| audiobook_app | GET | `/` | 메인 페이지 |
| audiobook_app | POST | `/generate` | 오디오북 생성 |
| audiobook_app | GET | `/download/{file}` | 다운로드 |

---

## ⚠️ 자주 발생하는 오류

| 오류 | 원인 | 해결 |
|---|---|---|
| `GOOGLE_API_KEY not found` | .env 미설정 | `.env` 파일에 키 입력 확인 |
| `ResourceExhausted (429)` | API 한도 초과 | 잠시 대기 후 재시도 |
| `PermissionDenied (403)` | 키 권한 없음 | AI Studio에서 키 재발급 |
| `ModuleNotFoundError` | 패키지 미설치 | `pip install -r requirements.txt` 실행 |
| WAV 재생 안됨 | PCM → WAV 변환 누락 | `pcm_to_wav()` 함수 호출 확인 |

---

## 📚 참고 자료

- [Google AI Studio](https://aistudio.google.com)
- [Gemini API 문서](https://ai.google.dev/docs)
- [Lyria Real Time](https://deepmind.google/models/lyria/lyria-realtime/)
- [FastAPI 문서](https://fastapi.tiangolo.com)
- [librosa 문서](https://librosa.org/doc/latest/)
