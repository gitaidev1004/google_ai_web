from google import genai
from google.genai import types
import os
from dotenv import load_dotenv

load_dotenv()


class GeminiService:
    def __init__(self):
        # 최신 SDK 방식의 클라이언트 초기화
        self.client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))
        self.model_id = "gemini-2.0-flash"

    async def get_chat_response(self, user_input: str, history: list = []):
        """
        history 인자는 [{'role': 'user', 'parts': [{'text':'...'}]},
                        {'role': 'model', 'parts': [{'text':'...'}]}] 형태
        """
        # 1. 채팅 세션 생성 (기존 대화 내역 주입)
        chat_session = self.client.aio.chats.create(
            model=self.model_id,
            history=history,
        )

        # 2. 메시지 전송 및 응답 수신
        response = await chat_session.send_message(user_input)

        # 3. 응답 텍스트 반환
        return response.text


def get_chatbot_response(user_input: str) -> str:
    """시스템 인스트럭션 예제 함수"""
    client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))

    # 시스템 인스트럭션 설정
    sys_instruct = (
        "너는 친절하고 유머러스한 파이썬 튜터야. "
        "모든 답변은 한국어로 하고, 코드는 항상 주석을 달아줘."
    )
    response = client.models.generate_content(
        model="gemini-2.0-flash",
        config=types.GenerateContentConfig(system_instruction=sys_instruct),
        contents=user_input,
    )
    return response.text
