# 구글 AI Studio PBL - 개발 환경 구축 가이드

> **Google AI Studio**를 활용한 프로젝트 기반 학습(PBL) 환경 구축 패키지입니다.  
> FastAPI + Uvicorn + Google Generative AI SDK를 기반으로 멀티미디어 AI 애플리케이션을 개발합니다.

---

## 📁 디렉터리 구조

```
google-ai-studio-pbl/
├── README.md                    # 이 파일
├── .env.example                 # 환경 변수 예시 파일
├── requirements.txt             # 필수 라이브러리 목록
├── requirements.in              # pip-tools용 상위 의존성 선언
├── pyproject.toml               # Poetry용 프로젝트 설정
├── main.py                      # FastAPI 메인 애플리케이션
├── app/
│   ├── __init__.py
│   ├── templates/
│   │   └── index.html           # Jinja2 HTML 템플릿 예시
│   └── static/
│       ├── css/
│       │   └── style.css        # 기본 스타일시트
│       ├── js/
│       │   └── app.js           # 프론트엔드 스크립트
│       └── images/              # 생성된 이미지 저장 디렉터리
└── scripts/
    ├── 01_setup_venv.bat        # 가상환경 생성 및 활성화 (Windows)
    ├── 02_install_packages.bat  # 패키지 설치 (Windows)
    ├── 03_run_server.bat        # 서버 실행 (Windows)
    ├── 01_setup_venv.sh         # 가상환경 생성 및 활성화 (Mac/Linux)
    ├── 02_install_packages.sh   # 패키지 설치 (Mac/Linux)
    └── 03_run_server.sh         # 서버 실행 (Mac/Linux)
```

---

## ✅ 사전 요구 사항

| 항목 | 버전 | 다운로드 |
|------|------|----------|
| Python | 3.12.x | https://www.python.org/downloads/release/python-3120 |
| VS Code | 최신 버전 | https://code.visualstudio.com/ |
| Google AI Studio API 키 | - | https://aistudio.google.com/api-keys |

---

## 🚀 빠른 시작 (Quick Start)

### 1단계: Python 3.12 설치

1. https://www.python.org/downloads/release/python-3120 에 방문
2. **Windows Installer (64-bit)** 다운로드
3. 설치 시 반드시 아래 두 항목 체크:
   - ✅ `Add python.exe to PATH`
   - ✅ `Use admin privileges when installing py.exe`
4. **[Install Now]** 클릭

설치 확인:
```cmd
python --version
# Python 3.12.0
```

---

### 2단계: 가상환경 생성 및 활성화

```cmd
:: 가상환경 생성
python -m venv pydev

:: 가상환경 활성화 (Windows)
pydev\Scripts\activate

:: 가상환경 활성화 (Mac/Linux)
source pydev/bin/activate
```

활성화 성공 시 터미널 프롬프트 앞에 `(pydev)` 가 표시됩니다.

---

### 3단계: 패키지 설치

```cmd
pip install fastapi uvicorn[standard] jinja2 google-genai Pillow moviepy pydub librosa python-dotenv
```

또는 requirements.txt로 한 번에 설치:

```cmd
pip install -r requirements.txt
```

---

### 4단계: 환경 변수 설정

`.env.example` 파일을 복사하여 `.env` 파일을 생성하고, API 키를 입력합니다:

```cmd
copy .env.example .env
```

`.env` 파일 편집:
```env
GOOGLE_API_KEY=여기에_발급받은_API_키_입력
```

> ⚠️ **주의**: `.env` 파일은 절대 GitHub 등 외부에 공개하지 마세요!

---

### 5단계: 서버 실행

```cmd
uvicorn main:app --reload
```

브라우저에서 http://127.0.0.1:8000 접속하여 확인합니다.

- API 문서 (Swagger UI): http://127.0.0.1:8000/docs
- API 문서 (ReDoc): http://127.0.0.1:8000/redoc

---

## 📦 주요 라이브러리 설명

| 라이브러리 | 역할 | 설명 |
|-----------|------|------|
| `fastapi` | 웹 프레임워크 | 빠르고 현대적인 Python API 프레임워크 |
| `uvicorn` | 웹 서버 | FastAPI를 실행하는 ASGI 서버 |
| `jinja2` | 템플릿 엔진 | HTML에 동적 데이터를 삽입 |
| `google-genai` | Google AI SDK | Gemini, Imagen, Veo 모델 연동 |
| `Pillow` | 이미지 처리 | 이미지 생성/변환/저장 |
| `moviepy` | 동영상 편집 | 비디오 클립 자르기/합치기/자막 삽입 |
| `pydub` | 오디오 편집 | 오디오 자르기/효과 처리 |
| `librosa` | 오디오 분석 | 박자/멜로디 등 음악 특징 분석 |
| `python-dotenv` | 환경 변수 관리 | `.env` 파일에서 API 키 안전하게 로드 |

---

## 🔑 Google AI Studio API 키 발급 방법

1. https://aistudio.google.com 접속 (Google 계정 로그인)
2. 왼쪽 하단 **"Get API key"** 클릭
3. **[API 키 만들기]** 버튼 클릭
4. 키 이름 입력 → 프로젝트 선택 또는 새 프로젝트 생성
5. 생성된 API 키를 복사하여 `.env` 파일에 저장

---

## 🧰 VS Code 필수 확장 프로그램

VS Code에서 `Ctrl+Shift+X`로 확장 패널을 열고 아래 항목을 검색하여 설치합니다:

| 확장 프로그램 | 설명 |
|--------------|------|
| `Python` | 파이썬 기본 지원 |
| `Python Extension Pack` | 파이썬 개발 도구 모음 |
| `Korean Language Pack` | VS Code 한국어 UI |

**기본 터미널을 Command Prompt로 변경하기:**
1. 터미널 패널 우측 상단 `∨` 버튼 클릭
2. **"Select Default Profile"** 선택
3. 목록에서 **"Command Prompt"** 선택

---

## 📋 패키지 관리 방법 비교

| 방법 | 적합한 규모 | 특징 |
|------|------------|------|
| `pip` | 소규모 | 단순하고 빠름 |
| `pip-tools` | 중규모 | 상위/하위 의존성 분리 관리 |
| `Poetry` | 대규모 | 선언·잠금·빌드 일체화 |

### pip (기본)
```cmd
pip install fastapi uvicorn[standard] sqlalchemy asyncpg
pip freeze > requirements.txt
pip install -r requirements.txt
```

### pip-tools
```cmd
pip install pip-tools
pip-compile requirements.in
pip-sync requirements.txt
```

### Poetry
```cmd
curl -sSL https://install.python-poetry.org | python3 -
poetry new myproj
poetry add fastapi uvicorn[standard] sqlalchemy asyncpg
poetry add --dev pytest black
poetry shell
poetry install --no-interaction
poetry build
```

---

## 🔧 가상환경 관련 명령어 모음

| 구분 | 명령어 | 설명 |
|------|--------|------|
| 가상환경 생성 | `python -m venv pydev` | `pydev` 이름으로 가상환경 생성 |
| 활성화 (Windows) | `pydev\Scripts\activate` | Windows CMD용 |
| 활성화 (Mac/Linux) | `source pydev/bin/activate` | Mac/Linux용 |
| 비활성화 | `deactivate` | 모든 OS 공통 |
| 패키지 설치 | `pip install <package>` | 가상환경 내 설치 |
| 목록 저장 | `pip freeze > requirements.txt` | 현재 패키지 버전 기록 |
| 환경 복원 | `pip install -r requirements.txt` | 동일 환경 재현 |
| 삭제 (Windows) | `rmdir /s pydev` | 가상환경 폴더 삭제 |
| 삭제 (Mac/Linux) | `rm -rf pydev` | 가상환경 폴더 삭제 |

---

## 🌐 Google AI Studio 주요 모델

### Gemini (텍스트/멀티모달)
- `gemini-2.5-flash` - 빠르고 효율적, 대량 처리에 적합
- `gemini-2.5-pro` - 복잡한 추론, 긴 컨텍스트 분석
- `gemini-2.5-flash-lite` - 최고 속도, 비용 효율
- `gemini-3-flash` - 최신 지능 + 빠른 속도
- `gemini-3-pro` - 최고 성능 에이전트형 모델

### 이미지 생성 (Nano Banana)
- `imagen-4` - 최고 품질 이미지 생성
- `gemini-2.5-flash-image` (Nano Banana) - 대화형 이미지 생성
- Nano Banana Pro - 고급 이미지 제어

### 비디오 생성 (VEO)
- `veo-2.0` - 고해상도 비디오
- `veo-3.0` - 비디오 + 오디오 동시 생성
- `veo-3.1` - 최신 버전, 장면 확장(1분+) 지원

### 오디오
- Gemini 2.5 Pro TTS - 텍스트 음성 변환
- Lyria RealTime - 실시간 스트리밍 음악 생성

---

## 📚 참고 자료

- Google AI Studio: https://aistudio.google.com/
- Gemini API 공식 문서: https://ai.google.dev/gemini-api/docs?hl=ko
- Gemini 모델 목록: https://ai.google.dev/gemini-api/docs/models?hl=ko
- FastAPI 공식 문서: https://fastapi.tiangolo.com/
- Python 공식 사이트: https://www.python.org/
- VS Code 다운로드: https://code.visualstudio.com/
