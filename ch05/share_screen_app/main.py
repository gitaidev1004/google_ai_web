"""
5.2 화면 인식(Share Screen) 시뮬레이션 애플리케이션
────────────────────────────────────────────────────
스크린샷 이미지를 업로드하면 Gemini 2.5 Flash 모델이
화면 내용을 분석하고 질문에 답변하는 웹 애플리케이션입니다.

(실제 WebRTC 기반 실시간 공유 대신 파일 업로드로 시뮬레이션합니다.)

실행 방법:
  1. .env.example을 .env로 복사 후 API 키 입력
  2. pip install -r requirements.txt
  3. python main.py
  4. http://127.0.0.1:8000 접속
"""

from fastapi import FastAPI, Request, Form, UploadFile, File
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from google import genai
from dotenv import load_dotenv
from PIL import Image
from io import BytesIO
import os
import base64

# ──────────────────────────────────────────────────────────────
# 환경 변수 로드
# ──────────────────────────────────────────────────────────────
load_dotenv()

# ──────────────────────────────────────────────────────────────
# 1. API 키 설정 및 Gemini 클라이언트 초기화
# ──────────────────────────────────────────────────────────────
API_KEY = os.environ.get("GEMINI_API_KEY", "YOUR_GEMINI_API_KEY_HERE")
if API_KEY == "YOUR_GEMINI_API_KEY_HERE":
    print("⚠️  경고: GEMINI_API_KEY 환경 변수가 설정되지 않았습니다.")

client = genai.Client(api_key=API_KEY)

# ──────────────────────────────────────────────────────────────
# 2. FastAPI 앱 및 템플릿 설정
# ──────────────────────────────────────────────────────────────
app = FastAPI(title="Gemini Share Screen Simulator")
templates = Jinja2Templates(directory="templates")

# 지원 질문 예시 목록
EXAMPLE_PROMPTS = [
    "이 화면에서 내가 무엇을 해야 하나요?",
    "화면에 표시된 에러 메시지의 원인과 해결 방법을 알려주세요.",
    "이 코드의 문제점을 찾아 개선 방법을 제안해 주세요.",
    "이 UI/UX 디자인을 평가하고 개선 사항을 알려주세요.",
    "화면의 내용을 한국어로 요약해 주세요.",
    "이 데이터에서 주요 인사이트를 찾아 설명해 주세요.",
]


# ──────────────────────────────────────────────────────────────
# 3. 라우팅
# ──────────────────────────────────────────────────────────────

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    """루트 페이지: 이미지 업로드 폼을 렌더링합니다."""
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "response_text": None,
            "image_base64": None,
            "input_prompt": EXAMPLE_PROMPTS[0],
            "example_prompts": EXAMPLE_PROMPTS,
            "error_message": None,
        },
    )


@app.post("/analyze_screen", response_class=HTMLResponse)
async def analyze_screen(
    request: Request,
    prompt: str = Form(...),
    screen_image: UploadFile = File(...),
):
    """
    업로드된 화면 이미지와 질문을 Gemini 모델에 전송하여
    분석 결과를 받아 렌더링합니다.

    처리 흐름:
      1. 업로드 파일 읽기
      2. PIL Image 객체로 변환
      3. 표시용 Base64 인코딩
      4. Gemini 2.5 Flash API 호출 (멀티모달: 텍스트 + 이미지)
      5. 결과 템플릿 렌더링
    """
    response_text = None
    image_base64 = None
    error_message = None

    try:
        # ── 1. 업로드 파일을 PIL Image로 변환 ──
        image_bytes = await screen_image.read()
        if not image_bytes:
            raise ValueError("업로드된 파일이 비어 있습니다.")

        image = Image.open(BytesIO(image_bytes))

        # RGBA → RGB 변환 (JPEG 저장 시 필요)
        if image.mode in ("RGBA", "P"):
            image = image.convert("RGB")

        # ── 2. 표시용 Base64 인코딩 ──
        buffer = BytesIO()
        image.save(buffer, format="JPEG", quality=85)
        image_base64 = base64.b64encode(buffer.getvalue()).decode("utf-8")

        # ── 3. Gemini API 호출 (텍스트 + PIL Image 멀티모달) ──
        api_response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=[prompt, image],
        )

        response_text = api_response.text

    except Exception as e:
        error_message = f"화면 분석 중 오류가 발생했습니다: {str(e)}"
        print(f"[ERROR] /analyze_screen: {e}")

    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "response_text": response_text,
            "image_base64": image_base64,
            "input_prompt": prompt,
            "example_prompts": EXAMPLE_PROMPTS,
            "error_message": error_message,
        },
    )


# ──────────────────────────────────────────────────────────────
# 4. 서버 실행
# ──────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
