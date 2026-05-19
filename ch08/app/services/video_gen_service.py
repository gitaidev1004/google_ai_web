"""
8.3 Veo 2/3 동영상 생성 서비스
"""
import asyncio
import logging
import os
import time
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)
OUTPUTS_DIR = Path("static/outputs")
OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)


def _get_client():
    from google import genai
    return genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))


# ---------------------------------------------------------------------------
# (1) 텍스트 → 비디오 생성
# ---------------------------------------------------------------------------

def generate_cinematic_video(prompt: str) -> Optional[str]:
    """
    Veo 모델로 시네마틱 비디오를 생성하고 파일 경로를 반환합니다.

    Veo API는 장시간 렌더링 작업이므로 폴링(polling)으로 완료를 대기합니다.
    """
    try:
        from google.genai import types

        client = _get_client()
        enhanced_prompt = (
            f"{prompt}, 4k, cinematic lighting, highly detailed, masterwork."
        )

        operation = client.models.generate_videos(
            model="veo-3.0-generate-preview",
            prompt=enhanced_prompt,
            config=types.GenerateVideosConfig(
                number_of_videos=1,
                aspect_ratio="16:9",
                duration_seconds=8,
            ),
        )

        # 완료될 때까지 폴링
        max_wait = 300  # 최대 5분
        elapsed = 0
        while not operation.done and elapsed < max_wait:
            time.sleep(10)
            elapsed += 10
            operation = client.operations.get(operation)

        if not operation.done:
            logger.error("[VideoService] 비디오 생성 타임아웃")
            return None

        video = operation.response.generated_videos[0]
        filename = f"video_{os.urandom(4).hex()}.mp4"
        output_path = OUTPUTS_DIR / filename

        # 비디오 데이터 저장
        client.files.download(file=video.video)
        video.video.save(str(output_path))

        logger.info(f"[VideoService] 비디오 생성 완료: {output_path}")
        return str(output_path)

    except Exception as e:
        logger.error(f"[VideoService] 비디오 생성 실패: {e}")
        return None


async def generate_cinematic_video_async(prompt: str) -> Optional[str]:
    """비동기 래퍼."""
    return await asyncio.to_thread(generate_cinematic_video, prompt)


# ---------------------------------------------------------------------------
# (2) 장면 확장 (Scene Extension / Continuation)
# ---------------------------------------------------------------------------

def extend_video_clip(base_video_id: str, extension_prompt: str) -> Optional[str]:
    """
    기존 비디오를 기반으로 이어지는 장면을 생성합니다.
    base_video_id: Google Files API에 업로드된 파일의 name 값
    """
    try:
        from google.genai import types

        client = _get_client()
        base_video = client.files.get(name=base_video_id)

        operation = client.models.generate_videos(
            model="veo-3.0-generate-preview",
            prompt=extension_prompt,
            config=types.GenerateVideosConfig(
                number_of_videos=1,
                aspect_ratio="16:9",
                reference_video=base_video,
            ),
        )

        max_wait = 300
        elapsed = 0
        while not operation.done and elapsed < max_wait:
            time.sleep(10)
            elapsed += 10
            operation = client.operations.get(operation)

        if not operation.done:
            return None

        video = operation.response.generated_videos[0]
        filename = f"extended_{os.urandom(4).hex()}.mp4"
        output_path = OUTPUTS_DIR / filename
        video.video.save(str(output_path))
        return str(output_path)

    except Exception as e:
        logger.error(f"[VideoService] 장면 확장 실패: {e}")
        return None


# ---------------------------------------------------------------------------
# (3) 첫 프레임 / 마지막 프레임 보간 (Interpolation)
# ---------------------------------------------------------------------------

def create_transition_video(
    first_img_path: str, last_img_path: str, prompt: str
) -> Optional[str]:
    """
    두 이미지 사이를 자연스럽게 연결하는 전환 영상을 생성합니다.
    """
    try:
        from google.genai import types
        from PIL import Image

        client = _get_client()
        first_img = Image.open(first_img_path)
        last_img = Image.open(last_img_path)

        operation = client.models.generate_videos(
            model="veo-3.0-generate-preview",
            prompt=prompt,
            config=types.GenerateVideosConfig(
                number_of_videos=1,
                first_frame=first_img,
                last_frame=last_img,
            ),
        )

        max_wait = 300
        elapsed = 0
        while not operation.done and elapsed < max_wait:
            time.sleep(10)
            elapsed += 10
            operation = client.operations.get(operation)

        if not operation.done:
            return None

        video = operation.response.generated_videos[0]
        filename = f"transition_{os.urandom(4).hex()}.mp4"
        output_path = OUTPUTS_DIR / filename
        video.video.save(str(output_path))
        return str(output_path)

    except Exception as e:
        logger.error(f"[VideoService] 전환 비디오 생성 실패: {e}")
        return None


# ---------------------------------------------------------------------------
# Pipeline alias
# ---------------------------------------------------------------------------

async def generate_clips(scenario: str) -> Optional[str]:
    """파이프라인에서 호출되는 통합 비디오 생성 함수."""
    return await generate_cinematic_video_async(scenario)
