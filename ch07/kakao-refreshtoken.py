#!/usr/bin/env python3
# =====================================================
# kakao-refreshtoken.py
# =====================================================
# 카카오 OAuth 2.0 인증 코드(code)를 이용해
# Access Token 과 Refresh Token 을 최초 발급합니다.
#
# 사용 순서:
#   1. 아래 설정값(client_id, client_secret, code)을 본인 값으로 교체합니다.
#   2. `python kakao-refreshtoken.py` 실행
#   3. 출력된 refresh_token 값을 kakao_mission.py 의 REFRESH_TOKEN 에 저장합니다.
#
# 주의:
#   - code 는 발급 후 약 10분 내에만 유효합니다.
#   - code 가 만료된 경우 7.4절 OAuth 인증 URL 을 다시 방문해 새 code 를 발급받으세요.
# =====================================================

import requests

# ──────────────────────────────────────────────────────
# ▼ 아래 세 값을 본인의 카카오 앱 설정에 맞게 교체하세요
# ──────────────────────────────────────────────────────
CLIENT_ID     = "98d6662f06849cbed2aa5f240edbd35b"   # REST API 키
CLIENT_SECRET = "kdhmhaI5q7BPKaOJdM7pLKhsCuLPNmwn"  # Client Secret
REDIRECT_URI  = "https://localhost:3000"             # 등록한 Redirect URI
AUTH_CODE     = "여기에_발급받은_code_값을_붙여넣으세요"  # OAuth 인증 후 URL에서 복사한 code 값
# ──────────────────────────────────────────────────────

TOKEN_URL = "https://kauth.kakao.com/oauth/token"

data = {
    "grant_type":    "authorization_code",
    "client_id":     CLIENT_ID,
    "client_secret": CLIENT_SECRET,
    "redirect_uri":  REDIRECT_URI,
    "code":          AUTH_CODE,
}

headers = {
    "Content-Type": "application/x-www-form-urlencoded;charset=utf-8"
}

print("=" * 60)
print(" 카카오 Access Token / Refresh Token 발급 요청 중...")
print("=" * 60)

response = requests.post(TOKEN_URL, data=data, headers=headers)

if response.status_code == 200:
    token_data = response.json()
    print("\n✅ 토큰 발급 성공!\n")
    print(f"  access_token              : {token_data.get('access_token', 'N/A')}")
    print(f"  token_type                : {token_data.get('token_type', 'N/A')}")
    print(f"  expires_in (초)           : {token_data.get('expires_in', 'N/A')}")
    print(f"  scope                     : {token_data.get('scope', 'N/A')}")
    print(f"  refresh_token             : {token_data.get('refresh_token', 'N/A')}")
    print(f"  refresh_token_expires_in  : {token_data.get('refresh_token_expires_in', 'N/A')}")
    print()
    print("━" * 60)
    print("  📋 아래 refresh_token 값을 kakao_mission.py 에 저장하세요:")
    print(f"  REFRESH_TOKEN = \"{token_data.get('refresh_token', '')}\"")
    print("━" * 60)
else:
    print(f"\n❌ 토큰 발급 실패!")
    print(f"  HTTP 상태 코드 : {response.status_code}")
    print(f"  오류 내용      : {response.text}")
    print()
    print("  ✔ 확인사항:")
    print("  1. AUTH_CODE 가 만료되지 않았는지 확인 (10분 이내)")
    print("  2. CLIENT_ID, CLIENT_SECRET 값이 올바른지 확인")
    print("  3. REDIRECT_URI 가 카카오 앱 설정과 일치하는지 확인")
