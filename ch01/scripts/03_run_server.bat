@echo off
:: ==============================================================
:: 03_run_server.bat - FastAPI 서버 실행 (Windows)
:: ==============================================================
:: 실행 전에 반드시 가상환경이 활성화되어 있어야 합니다.
:: 활성화 명령: pydev\Scripts\activate
:: 종료 방법: Ctrl + C
:: ==============================================================

echo.
echo ============================================
echo  Google AI Studio PBL - 서버 시작
echo ============================================
echo.

:: .env 파일 존재 여부 확인
if not exist ".env" (
    echo ⚠️  .env 파일이 없습니다.
    echo    .env.example 파일을 복사하여 .env를 만들고
    echo    GOOGLE_API_KEY를 입력해주세요.
    echo.
    echo    복사 명령어: copy .env.example .env
    echo.
    pause
    exit /b 1
)

:: 가상환경 활성화
call pydev\Scripts\activate 2>nul
if errorlevel 1 (
    echo ⚠️  가상환경 활성화 실패. 이미 활성화되어 있을 수 있습니다.
)

echo.
echo 🚀 FastAPI 서버를 시작합니다...
echo.
echo 📡 접속 URL:
echo    메인 화면:  http://127.0.0.1:8000
echo    API 문서:   http://127.0.0.1:8000/docs
echo    ReDoc:      http://127.0.0.1:8000/redoc
echo.
echo 🛑 서버 종료: Ctrl + C
echo.
echo ============================================
echo.

:: 프로젝트 루트에서 실행 (scripts 폴더의 상위 디렉터리)
cd /d "%~dp0.."

uvicorn main:app --reload --host 127.0.0.1 --port 8000

echo.
echo 서버가 종료되었습니다.
pause
