import os
from google import genai
from dotenv import load_dotenv

load_dotenv()


def get_image_client() -> genai.Client:
    """API 키를 로드하여 Gemini genai 클라이언트를 반환합니다."""
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise ValueError("GOOGLE_API_KEY 환경 변수가 설정되지 않았습니다.")
    client = genai.Client(api_key=api_key)
    return client


def get_genai_client() -> genai.Client:
    """범용 genai 클라이언트를 반환합니다."""
    return get_image_client()
