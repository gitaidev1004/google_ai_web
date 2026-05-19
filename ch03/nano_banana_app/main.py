from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from google import genai
from google.genai import types
from io import BytesIO
import base64
import os

# --- 1. API 키 설정 ---
# Google AI Studio에서 발급받은 API 키를 환경 변수로 설정합니다.
# 보안을 위해 'os.environ["GEMINI_API_KEY"]'를 사용하는 것을 강력히 권장합니다.
# 예: export GEMINI_API_KEY="YOUR_API_KEY"
try:
    API_KEY = os.environ["GEMINI_API_KEY"]
except KeyError:
    # 환경 변수가 설정되지 않은 경우, 개발 목적으로 여기에 직접 키를 입력할 수 있습니다.
    # 경고: 실제 운영 환경에서는 사용하지 마세요!
    API_KEY = "YOUR_GEMINI_API_KEY_HERE"
    print("경고: GEMINI_API_KEY 환경 변수가 설정되지 않았습니다. main.py 파일을 확인하세요.")

genai.configure(api_key=API_KEY)
client = genai.Client()

# --- 2. FastAPI 및 템플릿 설정 ---
app = FastAPI(title="Nano Banana AI Image Generator")
templates = Jinja2Templates(directory="templates")

# --- 3. 라우팅 및 로직 ---

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    """
    루트 페이지: 이미지 생성 폼을 렌더링합니다.
    """
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "generated_image_base64": None,
            "prompt": "Create a picture of a nano banana dish in a fancy restaurant with a Gemini theme"
        }
    )

@app.post("/generate", response_class=HTMLResponse)
async def generate_image_endpoint(request: Request, prompt: str = Form(...)):
    """
    이미지 생성 요청을 처리하고 결과를 표시합니다.
    """
    generated_image_base64 = None
    error_message = None

    # Nano Banana 주제를 강조하는 기본 프롬프트
    full_prompt = f"Nano Banana Project: {prompt}"

    try:
        # gemini-2.5-flash-image 모델을 사용하여 이미지 생성
        # 이 모델은 이미지 생성을 위한 텍스트 프롬프트와 멀티모달 콘텐츠(이미지, 비디오 등)를 처리합니다.
        # 응답에는 인라인 데이터로 이미지가 포함됩니다.
        response = client.models.generate_content(
            model="gemini-2.5-flash-image",
            contents=[full_prompt],
        )

        image_part = None
        for part in response.parts:
            # 응답에서 이미지 데이터(inline_data)를 포함하는 부분을 찾습니다.
            if part.inline_data is not None:
                image_part = part
                break

        if image_part:
            # PIL Image 객체 대신 BytesIO를 사용하여 바로 Base64 인코딩 준비
            image_data = image_part.inline_data.data

            # Base64로 인코딩하고 MIME 타입을 앞에 붙입니다.
            # MIME 타입은 이미지 응답의 mime_type을 사용합니다.
            encoded_img = base64.b64encode(image_data).decode('ascii')
            mime_type = image_part.inline_data.mime_type
            generated_image_base64 = f"data:{mime_type};base64,{encoded_img}"
        else:
            error_message = "이미지 생성 모델에서 이미지 응답을 받지 못했습니다. 텍스트 응답: " + response.text[:200]

    except Exception as e:
        error_message = f"이미지 생성 중 오류가 발생했습니다: {e}"

    # 결과 템플릿 렌더링
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "generated_image_base64": generated_image_base64,
            "prompt": prompt,
            "error_message": error_message
        }
    )

# --- 4. 서버 실행 ---
if __name__ == "__main__":
    import uvicorn
    # uvicorn.run(app, host="0.0.0.0", port=8000)
    # 핫 리로드를 위해 다음과 같이 실행할 수도 있습니다.
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
