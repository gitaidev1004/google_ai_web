#!/bin/bash
# ==============================================================
# 02_install_packages.sh - 필수 패키지 설치 (Mac/Linux)
# ==============================================================
# 사용법: source pydev/bin/activate && ./scripts/02_install_packages.sh
# ==============================================================

echo ""
echo "============================================"
echo " Google AI Studio PBL - 패키지 설치"
echo "============================================"
echo ""

echo "[1/3] pip 최신화..."
pip install --upgrade pip
echo ""

echo "[2/3] 주요 라이브러리 설치 중..."
pip install fastapi "uvicorn[standard]" jinja2 google-genai Pillow moviepy pydub librosa python-dotenv httpx aiofiles

echo ""
echo "[3/3] 설치된 패키지 목록 저장..."
pip freeze > requirements_installed.txt
echo "✅ requirements_installed.txt 저장 완료"

echo ""
echo "✅ 패키지 설치 완료!"
echo ""
echo "📌 다음 단계:"
echo "   1. cp .env.example .env"
echo "   2. .env 파일에 GOOGLE_API_KEY 입력"
echo "   3. ./scripts/03_run_server.sh 실행"
echo ""
