import os
import wave
from io import BytesIO
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()


class LyriaService:
    """Lyria 3 음악 생성 서비스 클래스"""

    # 지원하는 샘플링 레이트 매핑
    SAMPLE_RATES = {
        "standard": 24000,   # 기본 품질
        "high":     44100,   # CD 품질
        "studio":   48000,   # 스튜디오 품질
    }

    def __init__(self):
        self.client = genai.Client(
            api_key=os.getenv("GOOGLE_API_KEY")
        )
        # Lyria 3 모델 ID (정식 출시 후 변경될 수 있음)
        self.model_id = "lyria-realtime-exp"

    # ── 기본 음악 생성 ─────────────────────────────────────
    def generate_music(
        self,
        prompt: str,
        duration: float = 30.0,
        bpm: int = 120,
        key: str = "C",
        scale: str = "major",
        quality: str = "high",
    ) -> bytes:
        """
        기본 파라미터로 음악을 생성하고 WAV 바이트를 반환합니다.

        Args:
            prompt   : 음악 스타일 및 분위기 설명 (자연어)
            duration : 생성할 음악 길이 (초, 5.0 ~ 300.0)
            bpm      : 분당 비트 수 (60 ~ 200)
            key      : 음악 조성 (C, D, E, F, G, A, B)
            scale    : 장조/단조 (major / minor)
            quality  : 출력 품질 (standard / high / studio)

        Returns:
            WAV 형식의 바이트 데이터
        """
        sample_rate = self.SAMPLE_RATES.get(quality, 44100)
        channels    = 2 if quality in ("high", "studio") else 1

        response = self.client.models.generate_content(
            model=self.model_id,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_modalities=["AUDIO"],
                generation_config=types.GenerationConfig(
                    audio_config=types.AudioConfig(
                        duration_seconds=duration,
                        bpm=bpm,
                        key_signature=f"{key} {scale}",
                    )
                )
            )
        )

        pcm = response.candidates[0].content.parts[0].inline_data.data
        return self._pcm_to_wav(pcm, sample_rate, channels)

    # ── 고급 편곡 음악 생성 ────────────────────────────────
    def generate_arranged_music(
        self,
        base_prompt: str,
        instruments: list[str] | None = None,
        mood: str | None = None,
        structure: str | None = None,
        negative_prompt: str | None = None,
        guidance_scale: float = 3.0,
        duration: float = 60.0,
        bpm: int = 120,
    ) -> tuple[bytes, str]:
        """
        고급 편곡 옵션을 사용하여 음악을 생성합니다.

        Args:
            base_prompt     : 기본 음악 스타일 설명
            instruments     : 포함할 악기 목록 (예: ["piano", "drums", "bass"])
            mood            : 음악의 감정적 분위기 (예: "energetic", "peaceful")
            structure       : 음악 구조 명시 (예: "intro 8bars, verse 16bars")
            negative_prompt : 제외할 요소 (예: "no vocals, no drums")
            guidance_scale  : 프롬프트 준수 강도 (1.0=자유 ~ 5.0=엄격)
            duration        : 생성할 음악 길이 (초)
            bpm             : 분당 비트 수

        Returns:
            (wav_bytes, full_prompt) 튜플
        """
        parts = [base_prompt]

        if instruments:
            parts.append("featuring " + ", ".join(instruments))
        if mood:
            parts.append(f"{mood} mood")
        if structure:
            parts.append(f"structure: {structure}")

        full_prompt = ", ".join(parts)

        if negative_prompt:
            full_prompt += f" [exclude: {negative_prompt}]"

        print(f"[Lyria3] 프롬프트: {full_prompt}")
        print(f"[Lyria3] BPM={bpm}, 길이={duration}s, 가이던스={guidance_scale}")

        response = self.client.models.generate_content(
            model=self.model_id,
            contents=full_prompt,
            config=types.GenerateContentConfig(
                response_modalities=["AUDIO"],
            )
        )

        pcm = response.candidates[0].content.parts[0].inline_data.data
        wav = self._pcm_to_wav(pcm, 44100, 2)
        return wav, full_prompt

    # ── 내부 헬퍼 ─────────────────────────────────────────
    @staticmethod
    def _pcm_to_wav(
        pcm: bytes,
        sample_rate: int = 44100,
        channels: int = 2,
    ) -> bytes:
        """PCM 바이트 데이터를 WAV 바이트로 변환합니다."""
        buf = BytesIO()
        with wave.open(buf, "wb") as wf:
            wf.setnchannels(channels)
            wf.setsampwidth(2)              # 16-bit
            wf.setframerate(sample_rate)
            wf.writeframes(pcm)
        return buf.getvalue()


# ── 단독 실행 예시 ─────────────────────────────────────────
if __name__ == "__main__":
    service = LyriaService()

    print("=== 기본 음악 생성 ===")
    audio_data = service.generate_music(
        prompt="calm lo-fi hip hop for studying",
        duration=30.0,
        bpm=85,
        key="F",
        scale="major",
        quality="high",
    )
    with open("output_basic.wav", "wb") as f:
        f.write(audio_data)
    print("저장 완료: output_basic.wav")

    print("\n=== 고급 편곡 음악 생성 ===")
    audio_data2, prompt_used = service.generate_arranged_music(
        base_prompt="cinematic orchestral music for an epic fantasy game",
        instruments=["orchestra", "choir", "drums", "brass"],
        mood="heroic and dramatic",
        negative_prompt="no pop beats",
        duration=60.0,
        bpm=120,
    )
    with open("output_arranged.wav", "wb") as f:
        f.write(audio_data2)
    print(f"저장 완료: output_arranged.wav")
    print(f"사용된 프롬프트: {prompt_used}")
