"""
audiobook_app/services/mood_analyzer.py
────────────────────────────────────────────────────
Gemini 모델로 텍스트 분위기를 분석하고
어울리는 배경음악 설정을 반환하는 서비스.
"""

from google import genai
import os
import json
from dotenv import load_dotenv

load_dotenv()

# ── 분위기별 배경음악 프롬프트 매핑 ──────────────────────
MOOD_MUSIC_MAP: dict[str, dict] = {
    "adventure": {
        "prompt": "epic orchestral adventure music, heroic and exciting",
        "bpm": 120,
        "key": "D",
        "scale": "minor",
    },
    "romance": {
        "prompt": "romantic soft piano with gentle strings, warm and tender",
        "bpm": 72,
        "key": "G",
        "scale": "major",
    },
    "mystery": {
        "prompt": "mysterious ambient with subtle tension, dark and atmospheric",
        "bpm": 80,
        "key": "A",
        "scale": "minor",
    },
    "comedy": {
        "prompt": "playful jazz with light percussion, fun and bouncy",
        "bpm": 110,
        "key": "C",
        "scale": "major",
    },
    "horror": {
        "prompt": "dark atmospheric tension building, eerie and unsettling",
        "bpm": 60,
        "key": "E",
        "scale": "minor",
    },
    "educational": {
        "prompt": "calm ambient background for focus and learning, gentle",
        "bpm": 75,
        "key": "F",
        "scale": "major",
    },
    "neutral": {
        "prompt": "soft ambient background music, unobtrusive and pleasant",
        "bpm": 80,
        "key": "C",
        "scale": "major",
    },
}

# 지원하는 분위기 목록
SUPPORTED_MOODS = list(MOOD_MUSIC_MAP.keys())


class MoodAnalyzer:
    """
    텍스트의 분위기를 분석하여 배경음악 설정을 반환하는 클래스.

    Gemini 모델을 사용하여 텍스트를 adventure / romance /
    mystery / comedy / horror / educational / neutral 중
    하나로 분류합니다.
    """

    def __init__(self):
        self.client = genai.Client(
            api_key=os.getenv("GOOGLE_API_KEY")
        )

    def analyze(self, text: str) -> dict:
        """
        텍스트의 분위기를 분석하여 배경음악 설정을 반환합니다.

        Args:
            text: 분석할 텍스트 (앞 500자만 사용)

        Returns:
            {
                "mood":         str,   분위기 카테고리
                "music_config": dict,  Lyria 3 음악 생성 설정
            }
        """
        # 분위기 분류 프롬프트
        prompt = f"""다음 텍스트의 전체적인 분위기를 분석하여,
아래 목록 중 하나만 JSON으로 반환하세요.
목록: {', '.join(SUPPORTED_MOODS)}

반드시 아래 형식 그대로만 반환하세요 (다른 텍스트 금지):
{{"mood": "분위기명"}}

텍스트:
\"\"\"{text[:500]}\"\"\"
"""

        try:
            response = self.client.models.generate_content(
                model="gemini-2.0-flash",
                contents=prompt,
            )
            raw = response.text.strip()
            # 마크다운 코드 블록 제거
            raw = raw.replace("```json", "").replace("```", "").strip()
            result = json.loads(raw)
            mood   = result.get("mood", "neutral")

            # 유효하지 않은 분위기면 neutral로 대체
            if mood not in SUPPORTED_MOODS:
                mood = "neutral"

        except Exception as e:
            print(f"[MoodAnalyzer] 분류 실패, neutral 사용: {e}")
            mood = "neutral"

        music_config = MOOD_MUSIC_MAP[mood].copy()

        return {
            "mood":         mood,
            "music_config": music_config,
        }

    def get_music_config(self, mood: str) -> dict:
        """
        분위기 이름으로 음악 설정을 직접 조회합니다.

        Args:
            mood: 분위기 이름 (SUPPORTED_MOODS 중 하나)

        Returns:
            Lyria 3 음악 생성 설정 dict
        """
        return MOOD_MUSIC_MAP.get(mood, MOOD_MUSIC_MAP["neutral"]).copy()


# ── 단독 실행 예시 ─────────────────────────────────────────
if __name__ == "__main__":
    analyzer = MoodAnalyzer()

    samples = [
        "용사는 검을 들고 마왕의 성으로 달려갔다. 하늘에는 먹구름이 가득했다.",
        "두 사람은 서로를 바라보며 조용히 미소 지었다.",
        "교실에서는 오늘 파이썬 반복문을 배우기로 했습니다.",
        "으스스한 복도에서 발소리가 점점 가까워졌다...",
    ]

    for text in samples:
        result = analyzer.analyze(text)
        print(f"텍스트: {text[:30]}...")
        print(f"  분위기: {result['mood']}")
        print(f"  음악:   {result['music_config']['prompt']}\n")
