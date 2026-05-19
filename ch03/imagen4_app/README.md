# Imagen 4 AI 이미지 생성 앱

Google의 Imagen 4 모델을 활용한 FastAPI 기반 이미지 생성 웹 애플리케이션입니다.

## 실행 방법

### 1. 가상 환경 설정 및 패키지 설치

```bash
python -m venv pydev
# Windows
pydev\Scripts\activate
# Linux/macOS
source pydev/bin/activate

pip install -r requirements.txt
```

### 2. API 키 설정

Google AI Studio (https://aistudio.google.com) 에서 API 키를 발급받아 환경 변수로 설정합니다.

```bash
# Linux/macOS
export GOOGLE_API_KEY="YOUR_API_KEY"

# Windows (cmd)
set GOOGLE_API_KEY="YOUR_API_KEY"

# Windows (PowerShell)
$env:GOOGLE_API_KEY="YOUR_API_KEY"
```

또는 `main.py` 내 `genai.configure(api_key="YOUR_HARDCODED_GEMINI_API_KEY")` 부분에 직접 입력 (개발용)

### 3. 서버 실행

```bash
python main.py
```

### 4. 브라우저 접속

`http://127.0.0.1:8000` 또는 `http://localhost:8000` 으로 접속

## 참고

- https://ai.google.dev/gemini-api/docs/imagen?hl=ko
