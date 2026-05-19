"""
security/debug_utils.py
────────────────────────────────────────────────────
Gemini API 응답 디버깅 및 환경 변수 확인 유틸리티.
문제 발생 시 원인 파악에 활용합니다.
"""

import os
from dotenv import load_dotenv

load_dotenv()


def debug_response(response) -> None:
    """
    Gemini API 응답의 전체 구조를 콘솔에 출력합니다.

    Args:
        response: client.models.generate_content() 반환값
    """
    print("=" * 55)
    print("🔍 Gemini API 응답 디버그 정보")
    print("=" * 55)
    print(f"후보 수: {len(response.candidates)}")

    for i, cand in enumerate(response.candidates):
        print(f"\n[후보 {i}]")
        print(f"  finish_reason : {cand.finish_reason}")

        # 안전 등급 출력
        if hasattr(cand, "safety_ratings") and cand.safety_ratings:
            print("  안전 등급:")
            for rating in cand.safety_ratings:
                print(f"    {rating.category}: {rating.probability}")

        # 파트 정보 출력
        print(f"  parts 수: {len(cand.content.parts)}")
        for j, part in enumerate(cand.content.parts):
            if hasattr(part, "text") and part.text:
                preview = part.text[:100].replace("\n", "↵")
                print(f"  [part {j}] text   : {preview}...")
            if hasattr(part, "inline_data") and part.inline_data:
                data_len = len(part.inline_data.data)
                print(f"  [part {j}] audio  : {data_len:,} bytes")
                print(f"           mime_type: {part.inline_data.mime_type}")

    print("=" * 55)


def check_env() -> None:
    """
    환경 변수 설정 상태를 확인하고 콘솔에 출력합니다.
    API 키 노출을 방지하기 위해 앞 8자리만 표시합니다.
    """
    print("=" * 55)
    print("🔑 환경 변수 확인")
    print("=" * 55)

    keys_to_check = [
        "GOOGLE_API_KEY",
        "GEMINI_API_KEY",
    ]

    for key in keys_to_check:
        val = os.getenv(key)
        if val:
            masked = val[:8] + "..." + " (총 " + str(len(val)) + "자)"
            print(f"  ✅ {key}: {masked}")
        else:
            print(f"  ❌ {key}: 미설정")

    print("=" * 55)


def test_api_connection(api_key: str | None = None) -> bool:
    """
    Gemini API 연결 상태를 간단히 테스트합니다.

    Args:
        api_key: API 키 (None이면 환경변수에서 읽음)

    Returns:
        True = 연결 성공, False = 연결 실패
    """
    from google import genai

    key = api_key or os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
    if not key:
        print("❌ API 키가 설정되지 않았습니다.")
        return False

    try:
        client = genai.Client(api_key=key)
        response = client.models.generate_content(
            model="gemini-2.0-flash",
            contents="Hello! Just testing the connection. Reply with 'OK'."
        )
        print(f"✅ API 연결 성공: {response.text.strip()[:50]}")
        return True
    except Exception as e:
        print(f"❌ API 연결 실패: {type(e).__name__}: {e}")
        return False


# ── 단독 실행 ───────────────────────────────────────────
if __name__ == "__main__":
    check_env()
    print()
    test_api_connection()
