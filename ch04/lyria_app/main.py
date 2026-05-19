from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from dotenv import load_dotenv
import asyncio
import os
import json

load_dotenv()

app = FastAPI(title="Lyria RealTime Music Generator")
templates = Jinja2Templates(directory="templates")


# ── 연결 관리자 ──────────────────────────────────────────
class ConnectionManager:
    """활성 WebSocket 연결을 관리하는 클래스"""

    def __init__(self):
        self.active: list[WebSocket] = []

    async def connect(self, ws: WebSocket):
        await ws.accept()
        self.active.append(ws)
        print(f"[WS] 연결됨. 활성 연결 수: {len(self.active)}")

    def disconnect(self, ws: WebSocket):
        if ws in self.active:
            self.active.remove(ws)
        print(f"[WS] 해제됨. 활성 연결 수: {len(self.active)}")

    async def send_bytes(self, ws: WebSocket, data: bytes):
        await ws.send_bytes(data)

    async def send_text(self, ws: WebSocket, msg: str):
        await ws.send_text(msg)


manager = ConnectionManager()


# ── 라우팅 ───────────────────────────────────────────────

@app.get("/", response_class=HTMLResponse)
async def get(request: Request):
    """메인 페이지 렌더링"""
    return templates.TemplateResponse("index.html", {"request": request})


# ── WebSocket 엔드포인트 ──────────────────────────────────

@app.websocket("/ws/music")
async def music_stream(ws: WebSocket):
    """
    실시간 음악 스트리밍 WebSocket 엔드포인트.

    클라이언트로부터 JSON 설정(prompt, bpm)을 수신하고
    오디오 청크를 실시간으로 스트리밍합니다.

    실제 Lyria API 연동 시:
        while True 루프 내부의 더미 데이터 생성 부분을
        실제 Lyria API session.play() 호출로 교체합니다.
    """
    await manager.connect(ws)

    BPM = 120
    CHUNK_SIZE = 4096       # 한 번에 전송할 오디오 청크 크기 (bytes)
    current_prompt = ""

    try:
        # ① 클라이언트로부터 초기 설정 수신
        raw = await ws.receive_text()
        config = json.loads(raw)
        current_prompt = config.get("prompt", "ambient music")
        BPM = int(config.get("bpm", 120))

        print(f"[WS] 프롬프트: '{current_prompt}', BPM: {BPM}")

        # ② 시작 신호 전송
        await manager.send_text(
            ws,
            json.dumps({
                "type": "started",
                "prompt": current_prompt,
                "bpm": BPM
            })
        )

        # ③ 스트리밍 루프
        #   ─────────────────────────────────────────────────
        #   실제 Lyria API 연동 시 이 부분을 교체합니다:
        #
        #   async for chunk in lyria_session.play():
        #       await manager.send_bytes(ws, chunk.audio_data)
        #   ─────────────────────────────────────────────────
        while True:
            # BPM에 맞춘 전송 간격 계산
            interval = 60.0 / BPM * 0.5

            # [시뮬레이션] 더미 오디오 청크 생성
            # 실제 서비스에서는 Lyria API 응답 데이터로 교체
            dummy_chunk = os.urandom(CHUNK_SIZE)
            await manager.send_bytes(ws, dummy_chunk)

            # ④ 실시간 프롬프트 변경 메시지 확인 (논블로킹)
            try:
                msg = await asyncio.wait_for(
                    ws.receive_text(), timeout=0.01
                )
                update = json.loads(msg)
                if update.get("type") == "update_prompt":
                    current_prompt = update.get("prompt", current_prompt)
                    BPM = int(update.get("bpm", BPM))
                    interval = 60.0 / BPM * 0.5
                    print(f"[WS] 프롬프트 변경: '{current_prompt}', BPM: {BPM}")
                    await manager.send_text(
                        ws,
                        json.dumps({
                            "type": "updated",
                            "prompt": current_prompt,
                            "bpm": BPM
                        })
                    )
            except asyncio.TimeoutError:
                pass  # 변경 메시지 없음 — 정상적으로 계속 진행

            await asyncio.sleep(interval)

    except WebSocketDisconnect:
        print(f"[WS] 클라이언트 연결 해제. 마지막 프롬프트: '{current_prompt}'")
    except Exception as e:
        print(f"[WS] 오류 발생: {type(e).__name__}: {e}")
    finally:
        manager.disconnect(ws)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
