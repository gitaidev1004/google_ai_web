"""
8.2 Lyria BGM 스트리밍 엔드포인트
"""
import logging

from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from app.services.music_service import create_bgm_stream

router = APIRouter(tags=["audio"])
logger = logging.getLogger(__name__)


@router.get("/stream-music")
async def stream_music(theme: str):
    """
    Lyria RealTime 모델로부터 배경음악을 실시간 스트리밍합니다.
    HTML5 <audio> 태그 또는 Web Audio API로 바로 재생 가능합니다.
    """
    music_stream = create_bgm_stream(theme)

    if music_stream is None:
        from fastapi import HTTPException
        raise HTTPException(status_code=500, detail="BGM 스트림 생성 실패")

    async def audio_generator():
        try:
            for chunk in music_stream:
                try:
                    data = chunk.candidates[0].content.parts[0].inline_data.data
                    if data:
                        yield data
                except (IndexError, AttributeError):
                    continue
        except Exception as e:
            logger.error(f"[MusicStream] 스트리밍 오류: {e}")

    return StreamingResponse(audio_generator(), media_type="audio/mpeg")
