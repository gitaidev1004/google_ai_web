# Nano Banana AI 이미지 생성 앱

Google의 Gemini 모델(gemini-2.5-flash-image)을 활용한 FastAPI 기반 이미지 생성 웹 애플리케이션입니다.

## 프로젝트 구조

```
nano_banana_app/
├── main.py             # FastAPI 애플리케이션 및 이미지 생성 로직
├── requirements.txt    # 필요한 Python 패키지 목록
└── templates/
        └── index.html      # Jinja2 템플릿 (웹 페이지 UI)
```

## 실행 방법

### 1. 프로젝트 폴더 이동

```bash
cd nano_banana_app
```

### 2. 가상 환경 설정 및 패키지 설치

```bash
python -m venv venv

# Linux/macOS
source venv/bin/activate

# Windows
venv\Scripts\activate

pip install -r requirements.txt
```

### 3. API 키 설정

Google AI Studio (https://aistudio.google.com) 에서 API 키를 발급받아 환경 변수로 설정합니다.

```bash
# Linux/macOS
export GEMINI_API_KEY="YOUR_API_KEY"

# Windows (cmd)
set GEMINI_API_KEY="YOUR_API_KEY"

# Windows (PowerShell)
$env:GEMINI_API_KEY="YOUR_API_KEY"
```

### 4. 서버 실행

```bash
python main.py
```

### 5. 브라우저 접속

`http://127.0.0.1:8000` 으로 접속

## 참고

- https://ai.google.dev/gemini-api/docs/image-generation?hl=ko
