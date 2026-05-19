"""
5.1 Veo를 활용한 비디오 생성형 애플리케이션
────────────────────────────────────────────
Google Veo 3.1 모델을 사용하여 텍스트 프롬프트로부터 비디오를 생성하고,
FastAPI + Jinja2 + Bootstrap 으로 서비스화한 웹 애플리케이션입니다.

실행 방법:
  1. .env.example을 .env로 복사 후 API 키 입력
  2. pip install -r requirements.txt
  3. python main.py
  4. http://127.0.0.1:8000 접속
"""

from fastapi import FastAPI, Request, Form, HTTPException, BackgroundTasks
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from google import genai
from dotenv import load_dotenv
import time
import os
import uuid
import asyncio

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
    print("   .env 파일에 유효한 API 키를 입력하세요.")

client = genai.Client(api_key=API_KEY)

# ──────────────────────────────────────────────────────────────
# 2. FastAPI 앱 및 템플릿 설정
# ──────────────────────────────────────────────────────────────
app = FastAPI(title="Gemini Veo 3.1 Video Generator")
templates = Jinja2Templates(directory="templates")

# 생성된 비디오를 저장할 폴더 생성 (없으면 자동 생성)
STATIC_DIR = "static"
os.makedirs(STATIC_DIR, exist_ok=True)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

# ──────────────────────────────────────────────────────────────
# 3. 작업 상태 관리 딕셔너리
# ──────────────────────────────────────────────────────────────
# {operation_name: {"prompt": str, "status": str, "file_path": str, ...}}
active_operations: dict = {}
OPERATION_TIMEOUT = 600  # 10분 (초 단위)


# ──────────────────────────────────────────────────────────────
# 4. 백그라운드 폴링 함수
# ──────────────────────────────────────────────────────────────
async def poll_veo_operation(operation_name: str, prompt: str):
    """
    Veo 비디오 생성 작업의 상태를 10초 간격으로 확인(Polling)합니다.
    완료되면 파일을 로컬에 저장하고 상태를 DONE으로 변경합니다.
    """
    op_info = active_operations.get(operation_name)
    if not op_info:
        return

    start_time = op_info["start_time"]
    file_path = op_info["file_path"]

    try:
        while True:
            # 타임아웃 검사
            elapsed = int(time.time() - start_time)
            if elapsed > OPERATION_TIMEOUT:
                op_info["status"] = "TIMEOUT"
                op_info["message"] = f"⏱ 타임아웃: {OPERATION_TIMEOUT}초 이내에 완료되지 않았습니다."
                break

            # 작업 상태 조회
            operation = client.operations.get(operation_name)

            if operation.done:
                # ── 성공 처리 ──
                generated_video = operation.response.generated_videos[0]
                client.files.download(file=generated_video.video)
                generated_video.video.save(file_path)

                op_info["status"] = "DONE"
                op_info["message"] = f"✅ 생성 완료! (소요 시간: {elapsed}초)"
                break

            # ── 진행 중 ──
            op_info["status"] = "PENDING"
            op_info["message"] = f"⏳ 생성 중... ({elapsed}초 경과)"

            await asyncio.sleep(10)  # 10초 대기 후 재확인

    except Exception as e:
        op_info["status"] = "FAILED"
        op_info["message"] = f"❌ 오류 발생: {str(e)}"


# ──────────────────────────────────────────────────────────────
# 5. 라우팅
# ──────────────────────────────────────────────────────────────

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    """루트 페이지: 비디오 생성 폼과 현재 작업 목록을 렌더링합니다."""
    jobs = [{"name": k, **v} for k, v in active_operations.items()]
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "current_jobs": jobs,
            "default_prompt": (
                "A close up of two people staring at a cryptic drawing on a wall, "
                "torchlight flickering. A man murmurs, 'This must be it. "
                "That's the secret code.' The woman looks at him and whispering "
                "excitedly, 'What did you find?'"
            ),
        },
    )


@app.post("/generate", response_class=RedirectResponse)
async def start_veo_generation(
    prompt: str = Form(...),
    background_tasks: BackgroundTasks = None,
):
    """
    비디오 생성 요청을 Veo API에 전달하고,
    백그라운드 태스크로 상태를 폴링합니다.
    """
    try:
        # Veo API 호출 시작 (비동기 Operation 반환)
        operation = client.models.generate_videos(
            model="veo-3.1-generate-preview",
            prompt=prompt,
        )
        operation_name = operation.name
        unique_filename = f"veo_{uuid.uuid4()}.mp4"
        file_path = os.path.join(STATIC_DIR, unique_filename)

        # 작업 정보 저장
        active_operations[operation_name] = {
            "prompt": prompt,
            "status": "QUEUED",
            "file_path": file_path,
            "start_time": time.time(),
            "static_url": f"/static/{unique_filename}",
            "message": "📋 대기열에 추가되었습니다.",
        }

        # 백그라운드 폴링 시작
        background_tasks.add_task(poll_veo_operation, operation_name, prompt)

        return RedirectResponse(url=f"/?job={operation_name}", status_code=303)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Veo API 호출 실패: {e}")


@app.delete("/jobs/{operation_name}")
async def delete_job(operation_name: str):
    """완료된 작업을 목록에서 제거합니다."""
    if operation_name in active_operations:
        del active_operations[operation_name]
        return {"message": "작업이 삭제되었습니다."}
    raise HTTPException(status_code=404, detail="작업을 찾을 수 없습니다.")


# ──────────────────────────────────────────────────────────────
# 6. 서버 실행
# ──────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import uvicorn
    # ⚠️ reload=True는 BackgroundTasks와 충돌할 수 있으므로 사용하지 않음
    uvicorn.run("main:app", host="0.0.0.0", port=8000)
