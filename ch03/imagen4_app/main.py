from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from google import genai
from google.genai import types
from PIL import Image
import base64
from io import BytesIO
import os

# Google AI Studio에서 발급받은 API 키를 환경 변수로 설정하거나 여기에 직접 입력하세요.
# os.environ["GOOGLE_API_KEY"] = "YOUR_GEMINI_API_KEY"
# genai.configure(api_key=os.environ["GOOGLE_API_KEY"])

# API 키가 환경 변수에 설정되어 있지 않다면, 여기에 직접 입력하세요.
# 경고: 실제 서비스에서는 환경 변수를 사용하는 것이 보안상 더 좋습니다.
try:
    genai.configure(api_key=os.environ["GOOGLE_API_KEY"])
except KeyError:
    print("WARNING: GOOGLE_API_KEY environment variable not set. Please set it or hardcode it in main.py for development purposes.")
    # 개발 목적으로 여기에 직접 API 키를 입력할 수 있습니다.
    # genai.configure(api_key="YOUR_HARDCODED_GEMINI_API_KEY")

app = FastAPI()

# 템플릿 디렉토리 설정
templates = Jinja2Templates(directory="templates")

# 정적 파일 디렉토리 설정 (필요하다면 CSS, JS 파일 등을 여기에 둘 수 있습니다)
# 이 예제에서는 Bootstrap CDN을 사용하므로 'static' 디렉토리는 필수가 아닙니다.
# app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    """
    루트 페이지를 렌더링하고 이미지 생성 폼을 표시합니다.
    """
    return templates.TemplateResponse("index.html", {"request": request, "generated_images_base64": []})

@app.post("/generate_images", response_class=HTMLResponse)
async def generate_images_endpoint(request: Request, prompt: str = Form(...), num_images: int = Form(1)):
    """
    폼에서 받은 프롬프트로 이미지를 생성하고 결과를 웹 페이지에 표시합니다.
    """
    generated_images_base64 = []
    error_message = None

    if not genai.get_default_api_key():
        error_message = "Google API Key is not configured. Please set GOOGLE_API_KEY environment variable or hardcode it in main.py."
    else:
        try:
            client = genai.Client()
            response = client.models.generate_images(
                model='imagen-4.0-generate-001', # 또는 'dall-e-3' 등 다른 지원 모델
                prompt=prompt,
                config=types.GenerateImagesConfig(
                    number_of_images=num_images,
                )
            )

            for generated_image in response.generated_images:
                # PIL Image 객체를 BytesIO로 변환하여 Base64로 인코딩
                img_byte_arr = BytesIO()
                generated_image.image.save(img_byte_arr, format='PNG') # PNG 또는 JPEG 선택
                img_byte_arr = img_byte_arr.getvalue()
                encoded_img = base64.b64encode(img_byte_arr).decode('ascii')
                generated_images_base64.append(f"data:image/png;base64,{encoded_img}") # MIME 타입 설정

        except Exception as e:
            error_message = f"이미지 생성 중 오류가 발생했습니다: {e}"

    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "generated_images_base64": generated_images_base64,
            "prompt": prompt,
            "num_images": num_images,
            "error_message": error_message
        }
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
