from google import genai
from google.genai import types
import os
from dotenv import load_dotenv

load_dotenv()


def get_safe_response(user_prompt: str) -> str:
    """
    안전 설정이 적용된 Gemini 응답을 반환합니다.
    증오 표현은 낮은 임계값으로 엄격하게 차단하고,
    위험 콘텐츠는 명백한 경우에만 차단합니다.

    Args:
        user_prompt: 사용자 입력 프롬프트

    Returns:
        모델 응답 텍스트
    """
    client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))

    # 안전 설정 구성
    safety_settings = [
        types.SafetySetting(
            category="HARM_CATEGORY_HATE_SPEECH",
            threshold="BLOCK_LOW_AND_ABOVE",  # 약간의 위험만 감지되어도 차단
        ),
        types.SafetySetting(
            category="HARM_CATEGORY_DANGEROUS_CONTENT",
            threshold="BLOCK_ONLY_HIGH",  # 명백히 위험한 경우에만 차단 (창의적 답변 유도 시)
        ),
        types.SafetySetting(
            category="HARM_CATEGORY_HARASSMENT",
            threshold="BLOCK_MEDIUM_AND_ABOVE",  # 기본 설정: 중간 이상 차단
        ),
        types.SafetySetting(
            category="HARM_CATEGORY_SEXUALLY_EXPLICIT",
            threshold="BLOCK_MEDIUM_AND_ABOVE",  # 기본 설정: 중간 이상 차단
        ),
    ]

    response = client.models.generate_content(
        model="gemini-2.0-flash",
        config=types.GenerateContentConfig(safety_settings=safety_settings),
        contents=user_prompt,
    )
    return response.text


if __name__ == "__main__":
    test_prompt = "안전 설정 테스트: 파이썬으로 Hello World를 출력하는 코드를 작성해줘."
    print(get_safe_response(test_prompt))
