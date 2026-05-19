#!/usr/bin/env python3
# =====================================================
# kakao_server.py
# =====================================================
# React 프론트엔드와 카카오 API 사이의 중계 서버입니다.
# Flask 기반의 REST API 서버로, 아래 역할을 담당합니다.
#
#   [React 앱] → POST /send-summary → [이 서버] → [카카오 API] → [카카오톡]
#
# 실행 방법:
#   (venv) python kakao_server.py
#
# 기본 포트: 8000 (http://127.0.0.1:8000)
#
# 엔드포인트:
#   GET  /             - 서버 상태 확인 (health check)
#   POST /send-summary - 요약 내용을 받아 카카오톡으로 전송
# =====================================================

from flask import Flask, request, jsonify
from flask_cors import CORS
from kakao_mission import send_kakao_message

# Flask 앱 생성
app = Flask(__name__)

# CORS 설정: React 개발 서버(localhost:3000)에서의 요청만 허용
# 운영 환경에서는 실제 도메인으로 변경하세요.
CORS(app, resources={r"/*": {"origins": "http://localhost:3000"}})


# ── 엔드포인트 ────────────────────────────────────────

@app.route("/", methods=["GET"])
def health_check():
    """
    서버 상태 확인 엔드포인트 (Health Check)

    브라우저 또는 curl 로 접속하여 서버가 정상인지 확인합니다.
    예) curl http://127.0.0.1:8000

    Returns:
        JSON: {"ok": true, "message": "kakao_server is running"}
    """
    return jsonify({"ok": True, "message": "kakao_server is running"})


@app.route("/send-summary", methods=["POST"])
def send_summary():
    """
    React 프론트엔드로부터 뉴스 요약 내용을 받아
    카카오톡 '나에게 메시지 보내기'로 전송합니다.

    Request Body (JSON):
        {
            "summary": "전송할 요약 내용 텍스트"
        }

    Returns:
        JSON: {"ok": true}                      - 성공 시
        JSON: {"ok": false, "error": "..."}     - 실패 시 (400)
    """
    # 요청 본문(JSON) 파싱
    data    = request.get_json(silent=True)
    summary = data.get("summary", "").strip() if data else ""

    # 유효성 검사: summary 가 비어있으면 400 반환
    if not summary:
        return jsonify({"ok": False, "error": "summary is empty"}), 400

    try:
        # 카카오톡 메시지 전송
        send_kakao_message(summary)
        return jsonify({"ok": True})

    except Exception as e:
        # 전송 실패 시 500 오류 반환
        print(f"[kakao_server] ❌ 메시지 전송 오류: {e}")
        return jsonify({"ok": False, "error": str(e)}), 500


# ── 서버 실행 ─────────────────────────────────────────
if __name__ == "__main__":
    print("=" * 60)
    print(" NewsFlow - 카카오 중계 서버 시작")
    print("=" * 60)
    print("  주소: http://127.0.0.1:8000")
    print("  종료: Ctrl + C")
    print()
    app.run(host="127.0.0.1", port=8000, debug=True)
