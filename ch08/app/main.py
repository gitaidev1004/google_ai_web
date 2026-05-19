"""
AI Multimedia Creative Studio – FastAPI 진입점
"""
import logging
import os
from pathlib import Path

import uvicorn
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.api import generation, websocket_endpoint, music
from app.core.config import settings

# ---------------------------------------------------------------------------
# 로깅 설정
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# 디렉터리 초기화
# ---------------------------------------------------------------------------
for d in ["static/outputs", "static/uploads"]:
    Path(d).mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------------------
# FastAPI 앱 생성
# ---------------------------------------------------------------------------
app = FastAPI(
    title="AI Creative Studio",
    description="Nano Banana · Gemini TTS · Lyria · Veo 3.1 통합 멀티미디어 생성 플랫폼",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# 정적 파일 & 템플릿
# ---------------------------------------------------------------------------
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# ---------------------------------------------------------------------------
# 라우터 등록
# ---------------------------------------------------------------------------
app.include_router(generation.router, prefix="/api")
app.include_router(music.router, prefix="/api")
app.include_router(websocket_endpoint.router)

# ---------------------------------------------------------------------------
# 페이지 라우트
# ---------------------------------------------------------------------------

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("dashboard.html", {"request": request})


@app.get("/health")
async def health():
    return {"status": "ok", "version": "1.0.0"}


# ---------------------------------------------------------------------------
# 시작/종료 이벤트
# ---------------------------------------------------------------------------

@app.on_event("startup")
async def on_startup():
    logger.info("AI Creative Studio 서버 시작")
    # DB 테이블 생성 시도 (PostgreSQL 연결 실패 시 무시)
    try:
        from app.models.database import init_db
        init_db()
        logger.info("데이터베이스 초기화 완료")
    except Exception as e:
        logger.warning(f"DB 초기화 건너뜀 (연결 실패): {e}")


@app.on_event("shutdown")
async def on_shutdown():
    logger.info("AI Creative Studio 서버 종료")


# ---------------------------------------------------------------------------
# 직접 실행
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info",
    )
