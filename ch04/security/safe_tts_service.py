"""
security/safe_tts_service.py
────────────────────────────────────────────────────
Gemini 안전 설정(SafetySettings) + 사전 키워드 필터를
결합하여 유해 콘텐츠 생성을 차단하는 TTS 서비스.

설치:
    pip install google-genai python-dotenv

사용:
    svc = SafeTTSService()
    wav = svc.generate_wav("안녕하세요!")
    with open("out.wav", "wb") as f:
        f.write(wav.read())
"""

from google import genai
from google.genai import types
import os
import re
import wave
from io import BytesIO
from dotenv import load_dotenv

load_dotenv()


class SafeTTSService:
    """
    안전 설정이 적용된 TTS 서비스.

    보호 계층:
        1단계: 입력 텍스트 키워드 사전 필터링
        2단계: Gemini SafetySettings API 레벨 필터
        3단계: 응답 finish_reason 검사
    """

    # 차단할 키워드 패턴 (정규식)
    # 실제 서비스에서는 더 정교한 NLP 기반 필터 사용 권장
    BLOCKED_PATTERNS: list[str] = [
        r"사기|협박|범죄|마약|폭탄|살인|자살",
        r"fraud|threat|scam|bomb|kill|suicide",
        r"해킹|악성코드|바이러스 제작",
    ]

    def __init__(self):
        self.client = genai.Client(
            api_key=os.getenv("GOOGLE_API_KEY")
        )

        # Gemini 안전 설정 구성
        self.safety_settings = [
            types.SafetySetting(
                category="HARM_CATEGORY_HATE_SPEECH",
                threshold="BLOCK_LOW_AND_ABOVE",    # 엄격: 낮은 수준도 차단
            ),
            types.SafetySetting(
                category="HARM_CATEGORY_HARASSMENT",
                threshold="BLOCK_LOW_AND_ABOVE",    # 엄격
            ),
            types.SafetySetting(
                category="HARM_CATEGORY_DANGEROUS_CONTENT",
                threshold="BLOCK_MEDIUM_AND_ABOVE", # 중간: 명확한 경우만 차단
            ),
            types.SafetySetting(
                category="HARM_CATEGORY_SEXUALLY_EXPLICIT",
                threshold="BLOCK_LOW_AND_ABOVE",    # 엄격
            ),
        ]

    # ── 1단계: 사전 필터링 ──────────────────────────────
    def _pre_filter(self, text: str) -> bool:
        """
        입력 텍스트를 키워드 기반으로 사전 검사합니다.

        Returns:
            True  = 안전한 텍스트
            False = 차단 대상
        """
        for pattern in self.BLOCKED_PATTERNS:
            if re.search(pattern, text, re.IGNORECASE):
                return False
        return True

    # ── 핵심 TTS 생성 ────────────────────────────────────
    def generate(
        self,
        text: str,
        voice_name: str = "Kore",
    ) -> bytes:
        """
        안전 필터가 적용된 TTS PCM 데이터를 반환합니다.

        Args:
            text       : 음성으로 변환할 텍스트
            voice_name : 사용할 목소리 이름

        Returns:
            RAW PCM 바이트 데이터

        Raises:
            ValueError: 안전 정책 위반 또는 금지 키워드 포함 시
        """
        # 1단계: 키워드 사전 필터링
        if not self._pre_filter(text):
            raise ValueError(
                "입력 텍스트에 금지된 내용이 포함되어 있습니다. "
                "내용을 수정 후 다시 시도해 주세요."
            )

        # 2단계: Gemini API 호출 (SafetySettings 포함)
        response = self.client.models.generate_content(
            model="gemini-2.5-flash-preview-tts",
            contents=text,
            config=types.GenerateContentConfig(
                response_modalities=["AUDIO"],
                safety_settings=self.safety_settings,
                speech_config=types.SpeechConfig(
                    voice_config=types.VoiceConfig(
                        prebuilt_voice_config=types.PrebuiltVoiceConfig(
                            voice_name=voice_name
                        )
                    )
                ),
            )
        )

        # 3단계: 응답 안전 검사
        candidate = response.candidates[0]
        if hasattr(candidate, "finish_reason"):
            if str(candidate.finish_reason) == "SAFETY":
                raise ValueError(
                    "안전 정책으로 인해 콘텐츠 생성이 차단되었습니다. "
                    "입력 내용을 검토해 주세요."
                )

        return candidate.content.parts[0].inline_data.data

    def generate_wav(
        self,
        text: str,
        voice_name: str = "Kore",
        sample_rate: int = 24000,
        channels: int = 1,
    ) -> BytesIO:
        """
        안전 TTS를 생성하고 WAV BytesIO 객체를 반환합니다.

        Args:
            text        : 음성으로 변환할 텍스트
            voice_name  : 사용할 목소리 이름
            sample_rate : 샘플링 레이트 (기본 24000Hz)
            channels    : 채널 수 (기본 1=모노)

        Returns:
            seek(0) 완료된 WAV BytesIO 객체
        """
        pcm = self.generate(text, voice_name)
        buf = BytesIO()
        with wave.open(buf, "wb") as wf:
            wf.setnchannels(channels)
            wf.setsampwidth(2)           # 16-bit
            wf.setframerate(sample_rate)
            wf.writeframes(pcm)
        buf.seek(0)
        return buf


# ── 단독 실행 예시 ─────────────────────────────────────────
if __name__ == "__main__":
    svc = SafeTTSService()

    # 정상 텍스트 테스트
    test_text = "안녕하세요! 안전 설정이 적용된 TTS 서비스입니다."
    print(f"테스트 텍스트: {test_text}")

    try:
        wav_buf = svc.generate_wav(test_text, voice_name="Kore")
        with open("safe_output.wav", "wb") as f:
            f.write(wav_buf.read())
        print("✅ 생성 완료: safe_output.wav")
    except ValueError as e:
        print(f"❌ 차단됨: {e}")
