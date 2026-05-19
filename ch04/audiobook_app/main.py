"""
audiobook_app/main.py
────────────────────────────────────────────────────
텍스트 파일을 업로드하면:
  1. 텍스트 분위기 자동 분석
  2. Gemini TTS로 나레이션 음성 생성
  3. 분위기에 맞는 배경음악 추천
  4. 생성된 WAV 파일 다운로드

실행:
    uvicorn main:app --reload
"""

from fastapi import FastAPI, Request, UploadFile, File, Form
from fastapi.responses import HTMLResponse, FileResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from services.mood_analyzer import MoodAnalyzer
from google import genai
from google.genai import types
from dotenv import load_dotenv
import wave
import os
import uuid

load_dotenv()

app = FastAPI(title="SmartAudioBook", version="1.0.0")
templates  = Jinja2Templates(directory="templates")
client     = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))
analyzer   = MoodAnalyzer()

OUT_DIR = "outputs"
os.makedirs(OUT_DIR, exist_ok=True)

# TTS 상수
TTS_CHANNELS     = 1
TTS_RATE         = 24000
TTS_SAMPLE_WIDTH = 2


# ── 라우팅 ───────────────────────────────────────────────

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """메인 페이지"""
    # 기존 생성 파일 목록
    files = sorted(
        [f for f in os.listdir(OUT_DIR) if f.endswith(".wav")],
        key=lambda f: os.path.getmtime(os.path.join(OUT_DIR, f)),
        reverse=True,
    )[:10]  # 최근 10개만 표시
    return templates.TemplateResponse(
        "index.html",
        {"request": request, "result": None, "recent_files": files}
    )


@app.post("/generate")
async def generate_audiobook(
    request: Request,
    file: UploadFile = File(...),
    voice_name: str  = Form("Kore"),
):
    """
    텍스트 파일을 받아 오디오북(나레이션 WAV)을 생성합니다.

    Args:
        file       : 업로드할 텍스트 파일 (.txt)
        voice_name : TTS 목소리 선택
    """
    # ① 파일 읽기
    content = await file.read()
    text    = content.decode("utf-8", errors="ignore").strip()

    if not text:
        return JSONResponse({"error": "파일 내용이 비어 있습니다."}, 400)

    # ② 분위기 분석
    mood_result  = analyzer.analyze(text)
    mood         = mood_result["mood"]
    music_cfg    = mood_result["music_config"]
    print(f"[AudioBook] 분위기: {mood}, 배경음악 테마: {music_cfg['prompt']}")

    # ③ TTS 나레이션 생성 (최대 3,000자)
    tts_text = f"Speak warmly and clearly: {text[:3000]}"

    try:
        tts_response = client.models.generate_content(
            model="gemini-2.5-flash-preview-tts",
            contents=tts_text,
            config=types.GenerateContentConfig(
                response_modalities=["AUDIO"],
                speech_config=types.SpeechConfig(
                    voice_config=types.VoiceConfig(
                        prebuilt_voice_config=types.PrebuiltVoiceConfig(
                            voice_name=voice_name
                        )
                    )
                ),
            )
        )
        narration_pcm = tts_response.candidates[0].content.parts[0].inline_data.data

    except Exception as e:
        return templates.TemplateResponse(
            "index.html",
            {
                "request":      request,
                "result":       None,
                "error":        f"TTS 생성 실패: {e}",
                "recent_files": [],
            }
        )

    # ④ WAV 파일 저장
    fid    = str(uuid.uuid4())[:8]
    fname  = f"audiobook_{fid}.wav"
    fpath  = os.path.join(OUT_DIR, fname)

    with wave.open(fpath, "wb") as wf:
        wf.setnchannels(TTS_CHANNELS)
        wf.setsampwidth(TTS_SAMPLE_WIDTH)
        wf.setframerate(TTS_RATE)
        wf.writeframes(narration_pcm)

    # ⑤ 결과 페이지 반환
    result = {
        "file":        fname,
        "mood":        mood,
        "music_theme": music_cfg["prompt"],
        "music_bpm":   music_cfg["bpm"],
        "text_length": len(text),
        "voice":       voice_name,
    }

    files = sorted(
        [f for f in os.listdir(OUT_DIR) if f.endswith(".wav")],
        key=lambda f: os.path.getmtime(os.path.join(OUT_DIR, f)),
        reverse=True,
    )[:10]

    return templates.TemplateResponse(
        "index.html",
        {
            "request":      request,
            "result":       result,
            "error":        None,
            "recent_files": files,
        }
    )


@app.get("/download/{filename}")
async def download(filename: str):
    """생성된 오디오북 파일 다운로드"""
    fpath = os.path.join(OUT_DIR, filename)
    if not os.path.exists(fpath):
        return JSONResponse({"error": "파일을 찾을 수 없습니다."}, 404)
    return FileResponse(fpath, media_type="audio/wav", filename=filename)


@app.delete("/outputs/{filename}")
async def delete_output(filename: str):
    """생성 파일 삭제"""
    fpath = os.path.join(OUT_DIR, filename)
    if os.path.exists(fpath):
        os.remove(fpath)
        return {"deleted": filename}
    return JSONResponse({"error": "파일 없음"}, 404)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
