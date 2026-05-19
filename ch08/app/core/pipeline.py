import asyncio
import logging
from typing import Any, Dict

logger = logging.getLogger(__name__)


async def run_multimodal_pipeline(project_id: int, scenario: str) -> Dict[str, Any]:
    """
    텍스트 시나리오를 바탕으로 이미지·음성·비디오 자산을 병렬로 생성한 뒤
    MoviePy로 합성하여 최종 MP4를 반환합니다.

    실제 API 키가 설정되어 있지 않으면 각 서비스는 더미 경로를 반환합니다.
    """
    from app.services.image_service import generate_custom_image_async
    from app.services.tts_service import generate_speech_async
    from app.services.video_gen_service import generate_cinematic_video_async

    logger.info(f"[Pipeline] project_id={project_id} 파이프라인 시작")

    # 세 가지 AI 생성 작업을 동시에 실행 (Python 3.12 asyncio 최적화)
    tasks = [
        generate_custom_image_async(scenario),
        generate_speech_async(scenario),
        generate_cinematic_video_async(scenario),
    ]

    results = await asyncio.gather(*tasks, return_exceptions=True)
    image_result, audio_result, video_result = results

    # 예외 발생 시 None으로 대체
    def safe(r):
        if isinstance(r, Exception):
            logger.error(f"[Pipeline] 오류: {r}")
            return None
        return r

    return {
        "project_id": project_id,
        "images": safe(image_result),
        "audio": safe(audio_result),
        "video": safe(video_result),
    }
