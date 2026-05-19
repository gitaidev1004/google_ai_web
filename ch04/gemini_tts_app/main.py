from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.templating import Jinja2Templates
from google import genai
from google.genai import types
from dotenv import load_dotenv
import wave
from io import BytesIO
import os

# ── 환경 변수 로드 ──────────────────────────────────────
load_dotenv()

# ── 1. API 클라이언트 초기화 ────────────────────────────
API_KEY = os.getenv("GEMINI_API_KEY", "")
if not API_KEY:
    raise RuntimeError("GEMINI_API_KEY 환경 변수가 설정되지 않았습니다. .env 파일을 확인하세요.")

client = genai.Client(api_key=API_KEY)

# ── 2. FastAPI 앱 및 템플릿 설정 ───────────────────────
app = FastAPI(title="Gemini TTS Web App", version="1.0.0")
templates = Jinja2Templates(directory="templates")

# ── 오디오 출력 상수 ────────────────────────────────────
TTS_CHANNELS = 1        # 모노
TTS_RATE = 24000        # 24kHz
TTS_SAMPLE_WIDTH = 2    # 16-bit

# 지원 목소리 목록 (value, label)
VOICES = [
    ("Kore",  "Kore  - 한국어 최적화, 여성, 전문적"),
    ("Gabe",  "Gabe  - 영어, 남성, 신뢰감"),
    ("June",  "June  - 영어, 여성, 친근함"),
    ("Anna",  "Anna  - 영어, 여성, 차분함"),
    ("Aoede", "Aoede - 영어, 여성, 감성적"),
    ("Puck",  "Puck  - 영어, 남성, 경쾌함"),
    ("Charon","Charon - 영어, 남성, 깊고 극적"),
    ("Fenrir","Fenrir - 영어, 남성, 에너지"),
]


# ── 3. TTS 생성 핵심 함수 ──────────────────────────────
def generate_tts_audio(text_prompt: str, voice_name: str = "Kore") -> BytesIO:
    """
    Gemini API를 호출하여 TTS 오디오를 생성하고
    WAV 형식의 BytesIO 객체를 반환합니다.

    Args:
        text_prompt : 음성으로 변환할 텍스트
                      감정 지시어 포함 가능
                      예) 'Say cheerfully: 안녕하세요!'
        voice_name  : 사용할 목소리 이름 (기본값: Kore)

    Returns:
        seek(0)이 완료된 WAV BytesIO 객체

    Raises:
        RuntimeError: API 호출 실패 시
    """
    response = client.models.generate_content(
        model="gemini-2.5-flash-preview-tts",
        contents=text_prompt,
        config=types.GenerateContentConfig(
            response_modalities=["AUDIO"],
            speech_config=types.SpeechConfig(
                voice_config=types.VoiceConfig(
                    prebuilt_voice_config=types.PrebuiltVoiceConfig(
                        voice_name=voice_name,
                    )
                )
            ),
        )
    )

    # PCM 데이터 추출
    pcm_data = response.candidates[0].content.parts[0].inline_data.data

    # WAV 변환 (헤더 추가)
    buffer = BytesIO()
    with wave.open(buffer, "wb") as wf:
        wf.setnchannels(TTS_CHANNELS)
        wf.setsampwidth(TTS_SAMPLE_WIDTH)
        wf.setframerate(TTS_RATE)
        wf.writeframes(pcm_data)
    buffer.seek(0)
    return buffer


def pcm_to_wav(
    pcm_data: bytes,
    sample_rate: int = 24000,
    channels: int = 1,
    sample_width: int = 2,
) -> BytesIO:
    """
    PCM 바이트 데이터를 WAV 형식의 BytesIO 객체로 변환합니다.

    Args:
        pcm_data     : Gemini API가 반환한 RAW PCM 바이트
        sample_rate  : 샘플링 레이트 (기본값 24000Hz)
        channels     : 채널 수 (1=모노, 2=스테레오)
        sample_width : 샘플 너비 바이트 (2=16-bit)

    Returns:
        WAV 포맷의 BytesIO 객체 (seek(0) 완료 상태)
    """
    buffer = BytesIO()
    with wave.open(buffer, "wb") as wf:
        wf.setnchannels(channels)       # 채널 수 설정
        wf.setsampwidth(sample_width)   # 샘플 너비 설정
        wf.setframerate(sample_rate)    # 샘플링 레이트 설정
        wf.writeframes(pcm_data)        # PCM 데이터 쓰기
    buffer.seek(0)  # 읽기 위해 포인터를 처음으로 이동
    return buffer


# ── 4. 라우팅 ───────────────────────────────────────────

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    """메인 페이지: TTS 입력 폼 렌더링"""
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "audio_url": None,
            "input_text": "안녕하세요. 구글 제미나이 TTS 웹 서비스입니다.",
            "voices": VOICES,
            "selected_voice": "Kore",
        }
    )


@app.post("/tts", response_class=HTMLResponse)
async def process_tts(
    request: Request,
    text_input: str = Form(...),
    voice_name: str = Form("Kore"),
    emotion: str = Form(""),
):
    """TTS 요청을 처리하고 결과 페이지 반환"""
    from urllib.parse import quote

    # 감정 지시어 앞에 붙이기
    prompt = text_input
    if emotion:
        prompt = f"{emotion}: {text_input}"

    encoded_text = quote(prompt)
    encoded_voice = quote(voice_name)
    audio_url = f"/audio?text={encoded_text}&voice={encoded_voice}"

    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "audio_url": audio_url,
            "input_text": text_input,
            "voices": VOICES,
            "selected_voice": voice_name,
        }
    )


@app.get("/audio")
async def get_audio(text: str, voice: str = "Kore"):
    """텍스트를 TTS로 변환하여 WAV 스트림 반환"""
    try:
        audio_stream = generate_tts_audio(text, voice)
        return StreamingResponse(
            audio_stream,
            media_type="audio/wav",
            headers={"Content-Disposition": 'attachment; filename="tts_output.wav"'}
        )
    except Exception as e:
        return HTMLResponse(content=f"TTS 생성 오류: {e}", status_code=500)


# ── 5. 서버 실행 ────────────────────────────────────────
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
