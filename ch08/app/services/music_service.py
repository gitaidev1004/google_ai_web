"""
8.2 Lyria RealTime 배경음악(BGM) 스트리밍 생성 서비스
"""
import logging
import os
from typing import Generator, Optional

logger = logging.getLogger(__name__)


def create_bgm_stream(theme_prompt: str):
    """
    영상 테마에 맞는 배경음악 스트림을 생성합니다.
    Lyria RealTime 모델로부터 오디오 청크를 스트리밍 방식으로 반환합니다.
    """
    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))

        stream = client.models.generate_content(
            model="lyria-realtime-preview",
            contents=f"Generate cinematic background music for: {theme_prompt}",
            config=types.GenerateContentConfig(
                response_modalities=["AUDIO"]
            ),
            stream=True,
        )
        return stream

    except Exception as e:
        logger.error(f"[MusicService] BGM 스트림 생성 실패: {e}")
        return None


def generate_bgm_file(theme_prompt: str) -> Optional[str]:
    """
    배경음악을 파일로 저장하고 경로를 반환합니다.
    스트리밍을 지원하지 않는 환경을 위한 대안 함수입니다.
    """
    try:
        from google import genai
        from google.genai import types
        from pathlib import Path

        OUTPUTS_DIR = Path("static/outputs")
        OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)

        client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))
        response = client.models.generate_content(
            model="lyria-realtime-preview",
            contents=f"Generate cinematic background music for: {theme_prompt}",
            config=types.GenerateContentConfig(
                response_modalities=["AUDIO"]
            ),
        )

        for part in response.candidates[0].content.parts:
            if hasattr(part, "inline_data") and part.inline_data:
                import os as _os

                filename = f"bgm_{_os.urandom(4).hex()}.mp3"
                output_path = OUTPUTS_DIR / filename
                with open(output_path, "wb") as f:
                    f.write(part.inline_data.data)
                logger.info(f"[MusicService] BGM 저장 완료: {output_path}")
                return str(output_path)

        return None

    except Exception as e:
        logger.error(f"[MusicService] BGM 파일 생성 실패: {e}")
        return None
