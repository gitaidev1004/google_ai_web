"""
8.4 콘텐츠 생성 API 라우터
"""
import logging
import os
from typing import Optional

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, UploadFile, File, Form
from pydantic import BaseModel

from app.core.pipeline import run_multimodal_pipeline
from app.services.cache_service import get_cached_result, set_cache_result

router = APIRouter(tags=["generation"])
logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# 요청/응답 스키마
# ---------------------------------------------------------------------------

class GenerateRequest(BaseModel):
    scenario: str
    title: Optional[str] = "Untitled Project"


class GenerateResponse(BaseModel):
    status: str
    project_id: Optional[int] = None
    message: str
    url: Optional[str] = None
    source: Optional[str] = None


# ---------------------------------------------------------------------------
# 엔드포인트
# ---------------------------------------------------------------------------

@router.post("/generate/{project_id}", response_model=GenerateResponse)
async def start_generation_task(
    project_id: int,
    request: GenerateRequest,
    background_tasks: BackgroundTasks,
):
    """
    멀티미디어 콘텐츠 생성 태스크를 시작합니다.
    - 캐시 히트 시 즉시 URL 반환
    - 캐시 미스 시 백그라운드 작업 등록 후 즉시 응답
    """
    scenario = request.scenario.strip()
    if not scenario:
        raise HTTPException(status_code=422, detail="시나리오가 비어 있습니다.")

    # 1. 캐시 확인
    cached_url = await get_cached_result(scenario)
    if cached_url:
        return GenerateResponse(
            status="completed",
            project_id=project_id,
            url=cached_url,
            message="캐시된 결과를 반환합니다.",
            source="cache",
        )

    # 2. 백그라운드 작업 등록
    background_tasks.add_task(_run_and_cache, project_id, scenario)

    return GenerateResponse(
        status="processing",
        project_id=project_id,
        message="콘텐츠 생성이 시작되었습니다. 대시보드에서 진행 상황을 확인하세요.",
    )


async def _run_and_cache(project_id: int, scenario: str):
    """파이프라인 실행 후 결과를 캐시에 저장합니다."""
    result = await run_multimodal_pipeline(project_id, scenario)
    final_video = result.get("video")
    if final_video:
        await set_cache_result(scenario, final_video)
    logger.info(f"[Generation] project_id={project_id} 완료, 결과: {result}")


# ---------------------------------------------------------------------------
# 이미지 단독 생성
# ---------------------------------------------------------------------------

class ImageRequest(BaseModel):
    prompt: str
    ratio: str = "1:1"


@router.post("/generate/image")
async def generate_image(request: ImageRequest):
    """Nano Banana 이미지만 단독으로 생성합니다."""
    from app.services.image_service import generate_custom_image

    path = generate_custom_image(request.prompt, request.ratio)
    if not path:
        raise HTTPException(status_code=500, detail="이미지 생성에 실패했습니다.")
    return {"status": "completed", "path": path}


# ---------------------------------------------------------------------------
# 음성 단독 생성
# ---------------------------------------------------------------------------

class TTSRequest(BaseModel):
    text: str
    voice_style: str = "Charon"


@router.post("/generate/speech")
async def generate_speech_endpoint(request: TTSRequest):
    """Gemini TTS 음성만 단독으로 생성합니다."""
    from app.services.tts_service import generate_speech

    path = generate_speech(request.text, request.voice_style)
    if not path:
        raise HTTPException(status_code=500, detail="음성 생성에 실패했습니다.")
    return {"status": "completed", "path": path}


# ---------------------------------------------------------------------------
# 인페인팅
# ---------------------------------------------------------------------------

@router.post("/edit/inpaint")
async def inpaint_image(
    prompt: str = Form(...),
    original: UploadFile = File(...),
    mask: UploadFile = File(...),
):
    """마스크 영역을 프롬프트 내용으로 교체합니다."""
    import shutil
    from pathlib import Path

    upload_dir = Path("static/uploads")
    upload_dir.mkdir(parents=True, exist_ok=True)

    orig_path = upload_dir / original.filename
    mask_path = upload_dir / mask.filename

    with open(orig_path, "wb") as f:
        shutil.copyfileobj(original.file, f)
    with open(mask_path, "wb") as f:
        shutil.copyfileobj(mask.file, f)

    from app.services.image_service import edit_image_part

    result = edit_image_part(str(orig_path), str(mask_path), prompt)
    if not result:
        raise HTTPException(status_code=500, detail="인페인팅에 실패했습니다.")
    return {"status": "completed", "path": result}
