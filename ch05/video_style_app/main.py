"""
5.4 비디오 편집 및 스타일 전이(Video-to-Video) 웹 애플리케이션
────────────────────────────────────────────────────────────────
업로드된 비디오의 각 프레임에 AI 스타일을 적용하여
새로운 화풍의 비디오로 변환하는 웹 서비스입니다.

처리 파이프라인:
  1. 비디오 업로드
  2. 프레임 추출 (샘플링 적용)
  3. 각 프레임에 Gemini 이미지 생성 API로 스타일 적용
  4. 스타일 적용된 프레임을 비디오로 재조합
  5. 결과 비디오 다운로드 제공

실행 방법:
  1. .env.example을 .env로 복사 후 API 키 입력
  2. pip install -r requirements.txt
  3. python main.py
  4. http://127.0.0.1:8000 접속
"""

from fastapi import FastAPI, Request, Form, UploadFile, File, BackgroundTasks
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from google import genai
from dotenv import load_dotenv
import os
import uuid
import shutil
import asyncio
from utils import (
    extract_frames,
    apply_style_batch,
    build_video_from_frames,
)
from utils.style_transfer import STYLE_PRESETS

# ──────────────────────────────────────────────────────────────
# 환경 변수 로드
# ──────────────────────────────────────────────────────────────
load_dotenv()

# ──────────────────────────────────────────────────────────────
# 1. Gemini 클라이언트 초기화
# ──────────────────────────────────────────────────────────────
API_KEY = os.environ.get("GEMINI_API_KEY", "YOUR_GEMINI_API_KEY_HERE")
client = genai.Client(api_key=API_KEY)

# ──────────────────────────────────────────────────────────────
# 2. FastAPI 앱 설정
# ──────────────────────────────────────────────────────────────
app = FastAPI(title="Video Style Transfer")
templates = Jinja2Templates(directory="templates")

UPLOAD_DIR = "static/uploads"
OUTPUT_DIR = "static/outputs"
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

# 작업 상태 관리
jobs: dict = {}


# ──────────────────────────────────────────────────────────────
# 3. 백그라운드 스타일 전이 처리 함수
# ──────────────────────────────────────────────────────────────

async def process_style_transfer(
    job_id: str,
    video_path: str,
    style_key: str,
    sample_rate: int,
):
    """
    백그라운드에서 스타일 전이 파이프라인을 실행합니다.

    단계:
      1. 프레임 추출 (sample_rate에 따라 샘플링)
      2. 각 프레임에 스타일 적용 (Gemini API)
      3. 스타일된 프레임을 비디오로 합성
    """
    job = jobs[job_id]
    work_dir = os.path.join(UPLOAD_DIR, job_id)
    os.makedirs(work_dir, exist_ok=True)

    try:
        # ── 단계 1: 프레임 추출 ──
        job.update(status="EXTRACTING", message="🎞️ 프레임 추출 중...", progress=10)

        frame_dir = os.path.join(work_dir, "frames")
        info = extract_frames(
            video_path,
            frame_dir,
            sample_rate=sample_rate,
            max_frames=50,  # 처리 시간 제한을 위해 최대 50프레임
        )

        total_frames = info["extracted"]
        job.update(
            message=f"🎨 {total_frames}개 프레임에 스타일 적용 중...",
            status="STYLING",
            progress=20,
            total_frames=total_frames,
        )

        # ── 단계 2: 스타일 적용 (진행 상황 추적) ──
        style_prompt = STYLE_PRESETS.get(style_key, STYLE_PRESETS["ghibli"])
        styled_dir = os.path.join(work_dir, "styled")

        def update_progress(current: int, total: int):
            pct = 20 + int((current / total) * 60)  # 20% ~ 80%
            jobs[job_id].update(
                progress=pct,
                message=f"🎨 스타일 적용 중... ({current}/{total}프레임)",
                styled_frames=current,
            )

        # run_in_executor로 동기 함수를 비동기 실행
        styled_paths = await asyncio.get_event_loop().run_in_executor(
            None,
            lambda: apply_style_batch(
                client,
                info["frame_paths"],
                style_prompt,
                styled_dir,
                progress_callback=update_progress,
            ),
        )

        # ── 단계 3: 비디오 재조합 ──
        job.update(status="BUILDING", message="🔧 비디오 합성 중...", progress=85)

        output_path = os.path.join(OUTPUT_DIR, f"{job_id}_styled.mp4")
        build_video_from_frames(
            styled_paths,
            output_path,
            fps=info["effective_fps"],
            width=info["width"],
            height=info["height"],
        )

        job.update(
            status="DONE",
            message=f"✅ 완료! {style_key} 스타일이 적용된 비디오가 준비되었습니다.",
            progress=100,
            output_url=f"/static/outputs/{job_id}_styled.mp4",
        )

    except Exception as e:
        job.update(
            status="FAILED",
            message=f"❌ 오류: {str(e)}",
            progress=0,
        )
        print(f"[StyleApp] 오류 발생: {e}")


# ──────────────────────────────────────────────────────────────
# 4. 라우팅
# ──────────────────────────────────────────────────────────────

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "styles": {k: v[:80] + "..." for k, v in STYLE_PRESETS.items()},
            "jobs": list(jobs.values()),
        },
    )


@app.post("/transfer", response_class=RedirectResponse)
async def start_transfer(
    background_tasks: BackgroundTasks,
    video: UploadFile = File(...),
    style: str = Form(...),
    sample_rate: int = Form(default=3),
):
    job_id = str(uuid.uuid4())[:8]

    # 업로드된 비디오 저장
    ext = os.path.splitext(video.filename)[1] or ".mp4"
    video_path = os.path.join(UPLOAD_DIR, f"{job_id}{ext}")

    with open(video_path, "wb") as f:
        shutil.copyfileobj(video.file, f)

    jobs[job_id] = {
        "id": job_id,
        "original_filename": video.filename,
        "style": style,
        "sample_rate": sample_rate,
        "status": "QUEUED",
        "message": "📋 작업 대기 중...",
        "progress": 0,
        "total_frames": 0,
        "styled_frames": 0,
        "output_url": None,
    }

    background_tasks.add_task(
        process_style_transfer, job_id, video_path, style, sample_rate
    )
    return RedirectResponse(url="/", status_code=303)


@app.get("/job/{job_id}/status")
async def get_job_status(job_id: str):
    """작업 상태를 JSON으로 반환합니다 (AJAX 폴링용)."""
    if job_id not in jobs:
        return JSONResponse(status_code=404, content={"error": "작업 없음"})
    return jobs[job_id]


# ──────────────────────────────────────────────────────────────
# 5. 서버 실행
# ──────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000)
