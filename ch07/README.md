# NewsFlow 🗞️

Google Gemini AI가 뉴스를 분석·요약하고, 결과를 카카오톡으로 실시간 전송하는 서비스입니다.

---

## 📁 프로젝트 구조

```
newsflow/
├── src/                            # React 프론트엔드 소스
│   ├── components/
│   │   ├── Header.tsx              # 헤더 컴포넌트
│   │   ├── SearchInput.tsx         # 키워드 입력 컴포넌트
│   │   └── SummaryCard.tsx         # 요약 결과 카드 컴포넌트
│   ├── services/
│   │   └── geminiService.ts        # Gemini AI API 호출 서비스
│   ├── types/
│   │   └── index.ts                # TypeScript 타입 정의
│   ├── App.tsx                     # 메인 앱 컴포넌트
│   ├── main.tsx                    # 진입점
│   └── index.css                   # 전역 스타일 (Tailwind)
├── kakao-refreshtoken.py           # 카카오 토큰 최초 발급 스크립트
├── kakao_mission.py                # 카카오 메시지 전송 모듈
├── kakao_server.py                 # Flask 중계 서버
├── requirements.txt                # Python 패키지 목록
├── package.json                    # Node.js 패키지 목록
├── vite.config.ts                  # Vite 설정
├── tailwind.config.js              # Tailwind CSS 설정
├── tsconfig.json                   # TypeScript 설정
├── .env.example                    # 환경변수 예시 파일
└── .gitignore
```

---

## ⚙️ 전체 설정 순서

### STEP 1 — 환경 준비

- Node.js 18 이상 설치: https://nodejs.org
- Python 3.10 이상 설치: https://python.org
- Google 계정 및 카카오 계정 준비

---

### STEP 2 — Gemini API 키 발급

1. https://aistudio.google.com 접속 후 Google 계정으로 로그인
2. **[API 키 가져오기]** 클릭 → API 키 복사

---

### STEP 3 — 프론트엔드 환경변수 설정

프로젝트 루트에 `.env` 파일을 생성합니다.

```bash
cp .env.example .env
```

`.env` 파일을 열어 API 키를 입력합니다.

```
VITE_GEMINI_API_KEY=발급받은_Gemini_API_키
```

---

### STEP 4 — Node.js 패키지 설치 및 개발 서버 실행

```bash
npm install
npm run dev
```

브라우저에서 http://localhost:3000 으로 접속하면 NewsFlow 화면이 나타납니다.

---

### STEP 5 — 카카오 앱 생성 및 설정

1. https://developers.kakao.com 접속 후 카카오 계정으로 로그인
2. **[내 애플리케이션]** → **[애플리케이션 추가하기]**
3. 앱 이름: `NewsFlow` 입력 후 저장
4. **[앱 키]** 탭에서 **REST API 키** 확인 및 복사
5. **[보안]** 메뉴 → **Client Secret** 코드 생성 → 상태 **활성화**
6. **[플랫폼]** 메뉴 → **Web** 플랫폼 추가 → 사이트 도메인: `https://localhost:3000`
7. **[카카오 로그인]** 메뉴 → **활성화 설정**: ON
8. **[카카오 로그인]** → **Redirect URI 등록**: `https://localhost:3000`
9. **[동의항목]** 메뉴 → **카카오톡 메시지 전송**: 필수 동의 설정

---

### STEP 6 — 카카오 OAuth 인증 코드 발급

아래 URL을 브라우저에서 열고 카카오 로그인 후 `talk_message` 동의합니다.
`REST_API_KEY` 부분을 본인의 키로 교체하세요.

```
https://kauth.kakao.com/oauth/authorize?response_type=code&client_id=REST_API_KEY&redirect_uri=https://localhost:3000&scope=talk_message
```

로그인 완료 후 리다이렉트된 URL에서 `code=` 뒤의 값을 복사합니다.

```
https://localhost:3000/?code=여기가_인증_코드_값
```

---

### STEP 7 — Refresh Token 발급

`kakao-refreshtoken.py` 파일을 열어 아래 값들을 본인 것으로 수정합니다.

```python
CLIENT_ID     = "본인의_REST_API_키"
CLIENT_SECRET = "본인의_Client_Secret"
REDIRECT_URI  = "https://localhost:3000"
AUTH_CODE     = "STEP 6에서 복사한 code 값"
```

Python 가상환경을 생성하고 패키지를 설치한 후 실행합니다.

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate

pip install -r requirements.txt
python kakao-refreshtoken.py
```

출력된 `refresh_token` 값을 복사합니다.

---

### STEP 8 — kakao_mission.py 설정

`kakao_mission.py` 파일을 열어 아래 값들을 수정합니다.

```python
REST_API_KEY  = "본인의_REST_API_키"
CLIENT_SECRET = "본인의_Client_Secret"
REFRESH_TOKEN = "STEP 7에서 복사한_refresh_token_값"
```

테스트 메시지를 전송해 봅니다.

```bash
python kakao_mission.py
```

카카오톡 앱에 테스트 메시지가 수신되면 정상입니다.

---

### STEP 9 — Flask 서버 실행

```bash
python kakao_server.py
```

서버가 http://127.0.0.1:8000 에서 실행됩니다.

---

### STEP 10 — 통합 테스트

터미널 두 개를 열어 각각 실행합니다.

**[터미널 1] Vite 개발 서버**
```bash
npm run dev
```

**[터미널 2] Flask 백엔드 서버**
```bash
venv\Scripts\activate   # Windows
python kakao_server.py
```

브라우저에서 http://localhost:3000 접속 → 키워드 입력 → 검색 버튼 클릭

화면에 요약 결과가 표시되고, 카카오톡으로 메시지가 수신되면 완성입니다! 🎉

---

## 🛠️ 트러블슈팅

| 증상 | 원인 | 해결 방법 |
|------|------|-----------|
| 화면에 API 키 오류 | GEMINI_API_KEY 미설정 | `.env` 파일의 API 키 확인 |
| 카카오톡 메시지 미수신 | Refresh Token 만료 | STEP 6부터 OAuth 재인증 |
| Flask 서버 연결 오류 | 서버 미실행 | `python kakao_server.py` 재실행 |
| `code expired` 오류 | 인증 코드 만료 (10분) | OAuth 인증 URL 재방문 |
| `401 Unauthorized` | Access Token 만료 | `get_access_token()` 동작 확인 |

---

## 🔧 기술 스택

| 영역 | 기술 |
|------|------|
| 프론트엔드 | React 18, TypeScript, Vite, Tailwind CSS |
| AI 서비스 | Google Gemini API (gemini-1.5-flash) |
| 백엔드 | Python, Flask, flask-cors |
| 메시징 | 카카오 API (OAuth 2.0, 나에게 메시지 보내기) |
