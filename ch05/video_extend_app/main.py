"""
5.3 비디오 연장(Video Loop & Extend) 웹 애플리케이션
──────────────────────────────────────────────────────
마스터 프롬프트 + 클립별 동작 프롬프트를 통해
여러 비디오 클립을 순차적으로 생성하고 하나의 긴 영상으로 합치는
비디오 연장 웹 서비스입니다.

핵심 흐름:
  1. 사용자가 마스터 프롬프트와 클립 수를 입력
  2. 각 클립을 순차 생성 (이전 클립의 마지막 프레임을 다음 클립의 첫 프레임으로 활용)
  3. 생성된 클립들을 FFmpeg로 하나의 영상으로 병합
  4. 최종 영상 다운로드 제공

실행 방법:
  1. .env.example을 .env로 복사 후 API 키 입력
  2. pip install -r requirements.txt
  3. (선택) sudo apt-get install ffmpeg  또는  brew install ffmpeg
  4. python main.py
  5. http://127.0.0.1:8000 접속
"""

from fastapi import FastAPI, Request, Form, BackgroundTasks, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from google import genai
from dotenv import load_dotenv
import os
import uuid
import time
import asyncio
from utils import (
    generate_video_from_text,
    generate_video_from_image,
    extract_last_frame,
    merge_videos_ffmpeg,
    merge_videos_opencv,
)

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
app = FastAPI(title="Video Extend App")
templates = Jinja2Templates(directory="templates")

STATIC_DIR = "static/videos"
os.makedirs(STATIC_DIR, exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

# 작업 상태 관리
jobs: dict = {}

# 클립별 동작 프롬프트 예시
CLIP_ACTION_TEMPLATES = [
    "The scene begins with a gentle camera push-in.",
    "The subject moves slightly to the left, the light shifts warmly.",
    "A soft breeze causes subtle movement in the environment.",
    "The camera slowly pulls back to reveal more of the scene.",
]

# 마스터 프롬프트 예시 (피사체 + 배경 + 조명 설명)
MASTER_PROMPT_EXAMPLE = (
    "A young woman with flowing brown hair wearing a white dress, "
    "standing in a sunlit meadow with wildflowers. "
    "Golden hour lighting, cinematic quality, 4K resolution, soft bokeh background."
)


# ──────────────────────────────────────────────────────────────
# 3. 백그라운드 비디오 연장 처리 함수
# ──────────────────────────────────────────────────────────────

async def process_video_extend(
    job_id: str,
    master_prompt: str,
    clip_count: int,
):
    """
    백그라운드에서 여러 클립을 순차 생성하고 병합하는 함수입니다.

    각 클립 생성 흐름:
      - 클립 1: 텍스트 기반 생성
      - 클립 2~N: 이전 클립의 마지막 프레임 + 텍스트 기반 생성
    """
    job = jobs[job_id]
    clip_dir = os.path.join(STATIC_DIR, job_id)
    os.makedirs(clip_dir, exist_ok=True)

    generated_clips = []

    try:
        for i in range(clip_count):
            # 클립별 동작 프롬프트 선택 (순환)
            action = CLIP_ACTION_TEMPLATES[i % len(CLIP_ACTION_TEMPLATES)]
            full_prompt = f"{master_prompt} {action}"

            clip_path = os.path.join(clip_dir, f"clip_{i+1:03d}.mp4")
            job["status"] = f"GENERATING_{i+1}"
            job["message"] = f"🎬 클립 {i+1}/{clip_count} 생성 중..."
            job["progress"] = int((i / clip_count) * 80)

            if i == 0:
                # 첫 번째 클립: 텍스트 기반 생성
                await asyncio.get_event_loop().run_in_executor(
                    None,
                    lambda p=full_prompt, cp=clip_path: generate_video_from_text(
                        client, p, cp
                    ),
                )
            else:
                # 이후 클립: 이전 클립의 마지막 프레임 활용
                last_frame_path = os.path.join(clip_dir, f"last_frame_{i}.jpg")
                extract_last_frame(generated_clips[-1], last_frame_path)

                await asyncio.get_event_loop().run_in_executor(
                    None,
                    lambda p=full_prompt, lf=last_frame_path, cp=clip_path: generate_video_from_image(
                        client, p, lf, cp
                    ),
                )

            generated_clips.append(clip_path)
            job["clips"].append(f"/static/videos/{job_id}/clip_{i+1:03d}.mp4")

        # ── 클립 병합 ──
        job["status"] = "MERGING"
        job["message"] = f"🔗 {len(generated_clips)}개 클립을 하나의 영상으로 병합 중..."
        job["progress"] = 85

        output_path = os.path.join(STATIC_DIR, f"{job_id}_final.mp4")

        try:
            merge_videos_ffmpeg(generated_clips, output_path)
        except Exception:
            # FFmpeg 실패 시 OpenCV 대체
            print("[main] FFmpeg 실패, OpenCV로 병합 시도...")
            merge_videos_opencv(generated_clips, output_path)

        job["status"] = "DONE"
        job["message"] = f"✅ 완료! {clip_count}개 클립이 합쳐진 영상이 준비되었습니다."
        job["output_url"] = f"/static/videos/{job_id}_final.mp4"
        job["progress"] = 100

    except Exception as e:
        job["status"] = "FAILED"
        job["message"] = f"❌ 오류: {str(e)}"
        job["progress"] = 0


# ──────────────────────────────────────────────────────────────
# 4. 라우팅
# ──────────────────────────────────────────────────────────────

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "master_prompt_example": MASTER_PROMPT_EXAMPLE,
            "jobs": list(jobs.values()),
        },
    )


@app.post("/extend", response_class=RedirectResponse)
async def start_extend(
    background_tasks: BackgroundTasks,
    master_prompt: str = Form(...),
    clip_count: int = Form(default=3),
):
    if not 1 <= clip_count <= 5:
        raise HTTPException(status_code=400, detail="클립 수는 1~5 사이여야 합니다.")

    job_id = str(uuid.uuid4())[:8]
    jobs[job_id] = {
        "id": job_id,
        "master_prompt": master_prompt,
        "clip_count": clip_count,
        "status": "QUEUED",
        "message": "📋 작업 대기 중...",
        "progress": 0,
        "clips": [],
        "output_url": None,
        "created_at": time.time(),
    }

    background_tasks.add_task(process_video_extend, job_id, master_prompt, clip_count)
    return RedirectResponse(url="/", status_code=303)


@app.get("/job/{job_id}/status")
async def get_job_status(job_id: str):
    """작업 상태를 JSON으로 반환합니다 (AJAX 폴링용)."""
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="작업을 찾을 수 없습니다.")
    return jobs[job_id]


# ──────────────────────────────────────────────────────────────
# 5. 서버 실행
# ──────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000)
