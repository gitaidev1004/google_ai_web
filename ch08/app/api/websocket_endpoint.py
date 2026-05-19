"""
8.4 WebSocket 실시간 진행률 알림 엔드포인트
"""
import asyncio
import json
import logging

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

router = APIRouter(tags=["websocket"])
logger = logging.getLogger(__name__)

# 진행 단계 정의
STAGES = [
    {"progress": 10, "message": "시나리오 분석 중... (Gemini)"},
    {"progress": 30, "message": "Nano Banana 이미지 생성 중..."},
    {"progress": 55, "message": "Gemini TTS 나레이션 합성 중..."},
    {"progress": 75, "message": "Veo 3.1 비디오 렌더링 중..."},
    {"progress": 90, "message": "Lyria BGM 및 최종 합성 중..."},
    {"progress": 100, "message": "🎉 콘텐츠 제작 완료!"},
]


@router.websocket("/ws/progress/{project_id}")
async def websocket_endpoint(websocket: WebSocket, project_id: str):
    """
    클라이언트와 WebSocket 연결을 수립하고 단계별 진행률을 실시간 전송합니다.
    실제 환경에서는 파이프라인 이벤트와 연동하여 정확한 진행률을 전달합니다.
    """
    await websocket.accept()
    logger.info(f"[WS] project_id={project_id} 연결 수립")

    try:
        for stage in STAGES:
            await asyncio.sleep(2)  # 실제 API 처리 시간 시뮬레이션
            payload = json.dumps(stage, ensure_ascii=False)
            await websocket.send_text(payload)
            logger.debug(f"[WS] {project_id} → {stage}")

    except WebSocketDisconnect:
        logger.info(f"[WS] project_id={project_id} 클라이언트 연결 종료")
    except Exception as e:
        logger.error(f"[WS] 오류 발생: {e}")
        try:
            await websocket.send_text(
                json.dumps({"progress": -1, "message": f"오류: {e}"})
            )
        except Exception:
            pass
    finally:
        logger.info(f"[WS] project_id={project_id} 세션 종료")
