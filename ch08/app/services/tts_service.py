"""
8.2 Gemini TTS 오디오/음성 생성 서비스
"""
import asyncio
import logging
import os
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)
OUTPUTS_DIR = Path("static/outputs")
OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)


def generate_speech(text: str, voice_style: str = "Charon") -> Optional[str]:
    """
    텍스트를 입력받아 지정된 스타일의 MP3 오디오 파일을 생성합니다.
    사용 가능한 voice_style 예시: Charon, Kore, Fenrir, Aoede, Journey 등

    Returns:
        생성된 오디오 파일 경로 또는 None
    """
    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))

        response = client.models.generate_content(
            model="gemini-2.5-pro-preview-tts",
            contents=text,
            config=types.GenerateContentConfig(
                response_modalities=["AUDIO"],
                speech_config=types.SpeechConfig(
                    voice_config=types.VoiceConfig(
                        prebuilt_voice_config=types.PrebuiltVoiceConfig(
                            voice_name=voice_style
                        )
                    )
                ),
            ),
        )

        for part in response.candidates[0].content.parts:
            if hasattr(part, "inline_data") and part.inline_data:
                audio_data = part.inline_data.data
                filename = f"narration_{os.urandom(4).hex()}.mp3"
                output_path = OUTPUTS_DIR / filename
                with open(output_path, "wb") as f:
                    f.write(audio_data)
                logger.info(f"[TTS] 오디오 생성 완료: {output_path}")
                return str(output_path)

        logger.warning("[TTS] 응답에서 오디오 데이터를 찾을 수 없습니다.")
        return None

    except Exception as e:
        logger.error(f"[TTS] 음성 생성 실패: {e}")
        return None


async def generate_speech_async(
    text: str, voice_style: str = "Charon"
) -> Optional[str]:
    """비동기 래퍼 – asyncio 파이프라인에서 사용됩니다."""
    return await asyncio.to_thread(generate_speech, text, voice_style)


# ---------------------------------------------------------------------------
# Pipeline alias
# ---------------------------------------------------------------------------

async def generate_narration(scenario: str) -> Optional[str]:
    """파이프라인에서 호출되는 통합 TTS 함수."""
    return await generate_speech_async(scenario)
