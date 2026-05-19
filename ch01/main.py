"""
==============================================================
Google AI Studio PBL - FastAPI 메인 애플리케이션
==============================================================
실행 방법:
  uvicorn main:app --reload

접속 URL:
  - 메인 화면:   http://127.0.0.1:8000
  - Swagger UI:  http://127.0.0.1:8000/docs
  - ReDoc:       http://127.0.0.1:8000/redoc
==============================================================
"""

import os
import base64
from pathlib import Path
from dotenv import load_dotenv
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

# .env 파일에서 환경 변수 로드 (API 키 등)
load_dotenv()

# ── 앱 초기화 ─────────────────────────────────────────────────
app = FastAPI(
    title="Google AI Studio PBL",
    description="Gemini API를 활용한 멀티미디어 AI 애플리케이션",
    version="1.0.0",
)

# 정적 파일 및 템플릿 설정
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")

# 이미지 저장 디렉터리 생성
IMAGE_DIR = Path(os.getenv("IMAGE_SAVE_DIR", "app/static/images"))
IMAGE_DIR.mkdir(parents=True, exist_ok=True)


# ── 요청 모델 정의 ────────────────────────────────────────────
class TextRequest(BaseModel):
    prompt: str
    model: str = "gemini-2.5-flash"

class ImageRequest(BaseModel):
    prompt: str
    model: str = "gemini-2.5-flash"


# ── 라우터 ────────────────────────────────────────────────────

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """메인 홈 화면"""
    return templates.TemplateResponse(
        "index.html",
        {"request": request, "title": "Google AI Studio PBL"}
    )


@app.get("/health")
async def health_check():
    """서버 상태 확인"""
    api_key = os.getenv("GOOGLE_API_KEY")
    return {
        "status": "ok",
        "api_key_set": bool(api_key and api_key != "여기에_발급받은_API_키를_입력하세요"),
        "image_dir": str(IMAGE_DIR),
    }


@app.post("/api/generate/text")
async def generate_text(req: TextRequest):
    """
    Gemini 모델을 이용한 텍스트 생성 엔드포인트

    Args:
        req.prompt: 사용자가 입력한 프롬프트
        req.model:  사용할 Gemini 모델명

    Returns:
        생성된 텍스트 응답
    """
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key or api_key == "여기에_발급받은_API_키를_입력하세요":
        raise HTTPException(
            status_code=500,
            detail=".env 파일에 GOOGLE_API_KEY를 설정해주세요."
        )

    try:
        import google.generativeai as genai
        genai.configure(api_key=api_key)

        model = genai.GenerativeModel(req.model)
        response = model.generate_content(req.prompt)

        return {
            "success": True,
            "model": req.model,
            "prompt": req.prompt,
            "result": response.text,
        }

    except ImportError:
        raise HTTPException(
            status_code=500,
            detail="google-genai 패키지를 설치해주세요: pip install google-genai"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/generate/image")
async def generate_image(req: ImageRequest):
    """
    Imagen 모델을 이용한 이미지 생성 엔드포인트

    Args:
        req.prompt: 이미지 생성 프롬프트 (영문 권장)
        req.model:  사용할 이미지 모델명

    Returns:
        생성된 이미지의 경로 및 base64 데이터
    """
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key or api_key == "여기에_발급받은_API_키를_입력하세요":
        raise HTTPException(
            status_code=500,
            detail=".env 파일에 GOOGLE_API_KEY를 설정해주세요."
        )

    try:
        import google.generativeai as genai
        genai.configure(api_key=api_key)

        # imagen-3.0-generate-002 또는 호환 모델 사용
        imagen = genai.ImageGenerationModel("imagen-3.0-generate-002")
        result = imagen.generate_images(
            prompt=req.prompt,
            number_of_images=1,
            safety_filter_level="block_only_high",
            person_generation="allow_adult",
        )

        if not result.images:
            raise HTTPException(status_code=500, detail="이미지 생성 실패")

        # 이미지 저장
        image = result.images[0]
        filename = f"generated_{len(list(IMAGE_DIR.glob('*.png'))) + 1:04d}.png"
        save_path = IMAGE_DIR / filename

        with open(save_path, "wb") as f:
            f.write(image._image_bytes)

        # base64 인코딩하여 반환
        b64_data = base64.b64encode(image._image_bytes).decode("utf-8")

        return {
            "success": True,
            "prompt": req.prompt,
            "filename": filename,
            "image_url": f"/static/images/{filename}",
            "base64": f"data:image/png;base64,{b64_data}",
        }

    except ImportError:
        raise HTTPException(
            status_code=500,
            detail="google-genai 패키지를 설치해주세요: pip install google-genai"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/models")
async def list_models():
    """사용 가능한 Google AI 모델 목록 반환"""
    return {
        "gemini": [
            {"id": "gemini-2.5-flash",      "name": "Gemini 2.5 Flash",      "desc": "빠르고 효율적 - 대량 처리에 적합"},
            {"id": "gemini-2.5-pro",         "name": "Gemini 2.5 Pro",         "desc": "복잡한 추론, 긴 컨텍스트 분석"},
            {"id": "gemini-2.5-flash-lite",  "name": "Gemini 2.5 Flash-Lite",  "desc": "최고 속도, 비용 효율 최적화"},
            {"id": "gemini-3-flash",         "name": "Gemini 3 Flash",         "desc": "최신 지능 + 빠른 속도"},
            {"id": "gemini-3-pro",           "name": "Gemini 3 Pro",           "desc": "최고 성능 에이전트형 모델"},
        ],
        "image": [
            {"id": "imagen-4",                 "name": "Image 4",          "desc": "최고 품질 이미지 생성"},
            {"id": "gemini-2.5-flash-image",   "name": "Nano Banana",      "desc": "대화형 이미지 생성 (Gemini 2.5 Flash)"},
            {"id": "gemini-3-pro-image",        "name": "Nano Banana Pro",  "desc": "고급 이미지 제어 (Gemini 3 Pro)"},
        ],
        "video": [
            {"id": "veo-2.0", "name": "Veo 2.0", "desc": "고해상도 비디오 생성"},
            {"id": "veo-3.0", "name": "Veo 3.0", "desc": "비디오 + 오디오 동시 생성"},
            {"id": "veo-3.1", "name": "Veo 3.1", "desc": "장면 확장(1분+) 지원, 최신 버전"},
        ],
        "audio": [
            {"id": "gemini-2.5-pro-tts",  "name": "Gemini 2.5 Pro TTS",  "desc": "텍스트 음성 변환"},
            {"id": "lyria-realtime",       "name": "Lyria RealTime",       "desc": "실시간 스트리밍 음악 생성"},
        ],
    }


# ── 앱 직접 실행 ──────────────────────────────────────────────
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=os.getenv("HOST", "127.0.0.1"),
        port=int(os.getenv("PORT", 8000)),
        reload=os.getenv("DEBUG", "True").lower() == "true",
    )
