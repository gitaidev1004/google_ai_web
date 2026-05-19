#!/bin/bash
# ==============================================================
# 01_setup_venv.sh - 가상환경 생성 및 활성화 (Mac/Linux)
# ==============================================================
# 사용법: chmod +x scripts/01_setup_venv.sh && ./scripts/01_setup_venv.sh
# ==============================================================

set -e  # 오류 발생 시 스크립트 중단

echo ""
echo "============================================"
echo " Google AI Studio PBL - 가상환경 설정"
echo "============================================"
echo ""

# Python 버전 확인
echo "[1/3] Python 버전 확인 중..."
if command -v python3.12 &>/dev/null; then
    PYTHON_CMD="python3.12"
elif command -v python3 &>/dev/null; then
    PYTHON_CMD="python3"
else
    echo "❌ Python이 설치되지 않았습니다."
    echo "   https://www.python.org/downloads/release/python-3120"
    exit 1
fi

$PYTHON_CMD --version
echo ""

# 가상환경 생성
echo "[2/3] 가상환경 'pydev' 생성 중..."
$PYTHON_CMD -m venv pydev
echo "✅ 가상환경 'pydev' 생성 완료"
echo ""

# 활성화 안내
echo "[3/3] 가상환경 활성화 방법 안내..."
echo ""
echo "✅ 가상환경 설정 완료!"
echo ""
echo "📌 가상환경 활성화 명령어를 실행하세요:"
echo "   source pydev/bin/activate"
echo ""
echo "📌 다음 단계: 02_install_packages.sh 실행"
echo ""
