@echo off
:: ==============================================================
:: 01_setup_venv.bat - 가상환경 생성 및 활성화 (Windows)
:: ==============================================================
:: 사용법: 이 파일을 더블클릭하거나 cmd에서 실행
:: ==============================================================

echo.
echo ============================================
echo  Google AI Studio PBL - 가상환경 설정
echo ============================================
echo.

:: Python 버전 확인
echo [1/3] Python 버전 확인 중...
python --version
if errorlevel 1 (
    echo.
    echo ❌ Python이 설치되지 않았습니다.
    echo    https://www.python.org/downloads/release/python-3120
    echo    위 사이트에서 Python 3.12를 설치해주세요.
    pause
    exit /b 1
)

echo.
echo [2/3] 가상환경 'pydev' 생성 중...
python -m venv pydev
if errorlevel 1 (
    echo ❌ 가상환경 생성 실패
    pause
    exit /b 1
)
echo ✅ 가상환경 'pydev' 생성 완료

echo.
echo [3/3] 가상환경 활성화 중...
call pydev\Scripts\activate
if errorlevel 1 (
    echo ❌ 가상환경 활성화 실패
    pause
    exit /b 1
)

echo.
echo ✅ 가상환경 설정 완료!
echo.
echo 📌 다음 단계: 02_install_packages.bat 실행
echo.
echo 💡 TIP: 이후 작업 시 매번 아래 명령어로 가상환경을 활성화하세요.
echo         pydev\Scripts\activate
echo.
pause
