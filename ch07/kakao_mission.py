#!/usr/bin/env python3
# =====================================================
# kakao_mission.py
# =====================================================
# Refresh Token 을 이용해 Access Token 을 자동 갱신하고,
# 카카오톡 '나에게 메시지 보내기' API 를 호출합니다.
#
# 이 모듈은 kakao_server.py 에서 import 하여 사용합니다.
# 단독 실행 시 테스트 메시지를 전송합니다.
#
# 사용 방법:
#   - 단독 실행 (테스트):  python kakao_mission.py
#   - 서버에서 import:    from kakao_mission import send_kakao_message
# =====================================================

import requests
import json

# ──────────────────────────────────────────────────────
# ▼ 아래 세 값을 본인의 카카오 앱 정보로 교체하세요
# ──────────────────────────────────────────────────────
REST_API_KEY  = "98d6662f06849cbed2aa5f240edbd35b"   # REST API 키
CLIENT_SECRET = "kdhmhaI5q7BPKaOJdM7pLKhsCuLPNmwn"  # Client Secret
REFRESH_TOKEN = "kakao-refreshtoken.py 실행 후 저장한 refresh_token 값"
# ──────────────────────────────────────────────────────

# 카카오 API 엔드포인트
TOKEN_URL = "https://kauth.kakao.com/oauth/token"
SEND_URL  = "https://kapi.kakao.com/v2/api/talk/memo/default/send"


def get_access_token() -> str:
    """
    Refresh Token 을 이용해 항상 최신 Access Token 을 발급받습니다.

    Access Token 은 6시간(21,600초)마다 만료됩니다.
    Refresh Token 을 이용하면 사용자 재로그인 없이 자동으로 갱신할 수 있습니다.

    Returns:
        str: 발급된 access_token 문자열

    Raises:
        requests.HTTPError: API 호출 실패 시
    """
    headers = {
        "Content-Type": "application/x-www-form-urlencoded;charset=utf-8"
    }
    data = {
        "grant_type":    "refresh_token",
        "client_id":     REST_API_KEY,
        "client_secret": CLIENT_SECRET,
        "refresh_token": REFRESH_TOKEN,
    }

    resp = requests.post(TOKEN_URL, headers=headers, data=data)
    resp.raise_for_status()  # HTTP 오류 발생 시 예외 발생
    token_json = resp.json()

    # 새로운 Refresh Token 이 발급된 경우 안내 (약 1개월 이내 만료 시 자동 갱신)
    if "refresh_token" in token_json:
        print("[kakao_mission] ⚠ 새 refresh_token 이 발급되었습니다.")
        print(f"[kakao_mission]   NEW REFRESH_TOKEN: {token_json['refresh_token']}")
        print("[kakao_mission]   위 값을 REFRESH_TOKEN 변수에 업데이트하세요.")

    return token_json["access_token"]


def send_kakao_message(text: str) -> None:
    """
    카카오톡 '나에게 메시지 보내기' API 를 호출합니다.

    텍스트 형식의 메시지를 전송하며, 메시지 하단에
    [바로 확인] 버튼이 함께 표시됩니다.

    Args:
        text (str): 전송할 메시지 내용

    Raises:
        requests.HTTPError: API 호출 실패 시
    """
    # 1. 최신 Access Token 획득
    access_token = get_access_token()

    # 2. 요청 헤더 구성
    headers = {
        "Content-Type":  "application/x-www-form-urlencoded;charset=utf-8",
        "Authorization": f"Bearer {access_token}",
    }

    # 3. 카카오 메시지 템플릿 구성 (텍스트 타입)
    template_object = {
        "object_type": "text",
        "text":        text,         # 전송할 텍스트 내용
        "link": {
            "web_url":        "https://developers.kakao.com",
            "mobile_web_url": "https://developers.kakao.com",
        },
        "button_title": "바로 확인",  # 메시지 하단 버튼 텍스트
    }

    # 4. POST 요청 전송
    data = {
        "template_object": json.dumps(template_object, ensure_ascii=False)
    }

    response = requests.post(SEND_URL, headers=headers, data=data)

    # 5. 결과 출력
    if response.status_code == 200:
        print(f"[kakao_mission] ✅ 메시지 전송 성공 (status: {response.status_code})")
    else:
        print(f"[kakao_mission] ❌ 메시지 전송 실패 (status: {response.status_code})")
        print(f"[kakao_mission]    응답 내용: {response.text}")
        response.raise_for_status()


# ── 단독 실행 시 테스트 메시지 전송 ──────────────────
if __name__ == "__main__":
    print("=" * 60)
    print(" 카카오톡 메시지 전송 테스트")
    print("=" * 60)

    test_message = (
        "📰 NewsFlow 테스트 메시지\n\n"
        "안녕하세요! 카카오 연동이 정상적으로 설정되었습니다.\n\n"
        "이제 AI 뉴스 요약 결과가 카카오톡으로 전송됩니다."
    )

    try:
        send_kakao_message(test_message)
        print("\n카카오톡 앱에서 메시지를 확인하세요!")
    except Exception as e:
        print(f"\n오류 발생: {e}")
        print("\n확인사항:")
        print("  1. REFRESH_TOKEN 값이 올바른지 확인")
        print("  2. REST_API_KEY, CLIENT_SECRET 값 확인")
        print("  3. 카카오 앱의 talk_message 권한 동의 여부 확인")
