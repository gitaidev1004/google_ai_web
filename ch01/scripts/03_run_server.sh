#!/bin/bash
# ==============================================================
# 03_run_server.sh - FastAPI 서버 실행 (Mac/Linux)
# ==============================================================
# 사용법: source pydev/bin/activate && ./scripts/03_run_server.sh
# 종료: Ctrl + C
# ==============================================================

echo ""
echo "============================================"
echo " Google AI Studio PBL - 서버 시작"
echo "============================================"
echo ""

# .env 파일 확인
if [ ! -f ".env" ]; then
    echo "⚠️  .env 파일이 없습니다."
    echo "   cp .env.example .env 명령 후 GOOGLE_API_KEY를 입력해주세요."
    exit 1
fi

echo "🚀 FastAPI 서버를 시작합니다..."
echo ""
echo "📡 접속 URL:"
echo "   메인 화면:  http://127.0.0.1:8000"
echo "   API 문서:   http://127.0.0.1:8000/docs"
echo "   ReDoc:      http://127.0.0.1:8000/redoc"
echo ""
echo "🛑 서버 종료: Ctrl + C"
echo "============================================"
echo ""

# 스크립트 위치 기준 상위 디렉터리(프로젝트 루트)로 이동
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR/.."

uvicorn main:app --reload --host 127.0.0.1 --port 8000
