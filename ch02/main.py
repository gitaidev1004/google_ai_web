from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from fastapi.templating import Jinja2Templates
from fastapi.requests import Request
from pydantic import BaseModel
from services.gemini_service import GeminiService
from google.api_core import exceptions
import json

app = FastAPI()
templates = Jinja2Templates(directory="templates")
gemini = GeminiService()


class ChatRequest(BaseModel):
    message: str
    history: list = []  # 이전 대화 내역을 받기 위한 필드


@app.get("/")
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/api/chat")
async def chat(request: ChatRequest):
    try:
        # 비동기 호출을 통해 서버 자원 효율화
        response_text = await gemini.get_chat_response(request.message, request.history)
        return {"status": "success", "reply": response_text}
    except exceptions.ResourceExhausted:
        raise HTTPException(
            status_code=429, detail="현재 요청이 너무 많습니다. 잠시 후 다시 시도해 주세요."
        )
    except exceptions.InvalidArgument:
        raise HTTPException(status_code=400, detail="입력 형식이 잘못되었습니다.")
    except Exception as e:
        # 예상치 못한 에러는 로그를 남기고 일반적인 메시지 전송
        print(f"Error: {e}")
        raise HTTPException(status_code=500, detail="서버 내부 오류가 발생했습니다.")


@app.post("/api/chat/stream")
async def chat_stream(request: ChatRequest):
    async def event_generator():
        # 제미나이 스트리밍 세션 생성
        response_stream = await gemini.client.aio.models.generate_content_stream(
            model=gemini.model_id,
            contents=request.message,
        )

        async for chunk in response_stream:
            if chunk.text:
                # 데이터를 JSON 형태로 감싸서 보냄 (프론트에서 파싱하기 위함)
                yield f"data: {json.dumps({'text': chunk.text})}\n\n"

        yield "data: [DONE]\n\n"  # 종료 신호

    return StreamingResponse(event_generator(), media_type="text/event-stream")
