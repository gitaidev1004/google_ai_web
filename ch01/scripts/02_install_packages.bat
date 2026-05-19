@echo off
:: ==============================================================
:: 02_install_packages.bat - 필수 패키지 설치 (Windows)
:: ==============================================================
:: 실행 전에 반드시 가상환경이 활성화되어 있어야 합니다.
:: 활성화 명령: pydev\Scripts\activate
:: ==============================================================

echo.
echo ============================================
echo  Google AI Studio PBL - 패키지 설치
echo ============================================
echo.

:: 가상환경 활성화 확인
echo [1/4] pip 최신화...
python -m pip install --upgrade pip
echo.

echo [2/4] 주요 라이브러리 설치 중...
echo.
echo - FastAPI (웹 프레임워크)
echo - Uvicorn (웹 서버)
echo - Jinja2 (템플릿 엔진)
echo - google-genai (Google AI SDK)
echo - Pillow (이미지 처리)
echo - MoviePy (동영상 편집)
echo - PyDub + Librosa (오디오 처리)
echo - python-dotenv (환경 변수 관리)
echo.

pip install fastapi uvicorn[standard] jinja2 google-genai Pillow moviepy pydub librosa python-dotenv httpx aiofiles

if errorlevel 1 (
    echo.
    echo ❌ 패키지 설치 중 오류가 발생했습니다.
    echo    인터넷 연결을 확인하고 다시 시도해주세요.
    pause
    exit /b 1
)

echo.
echo [3/4] 설치된 패키지 목록 저장 (requirements.txt)...
pip freeze > requirements_installed.txt
echo ✅ requirements_installed.txt 저장 완료

echo.
echo [4/4] 설치 확인...
pip list

echo.
echo ✅ 패키지 설치 완료!
echo.
echo 📌 다음 단계:
echo    1. .env.example 파일을 .env로 복사: copy .env.example .env
echo    2. .env 파일을 열어 GOOGLE_API_KEY 값을 입력
echo    3. 03_run_server.bat 실행
echo.
pause
