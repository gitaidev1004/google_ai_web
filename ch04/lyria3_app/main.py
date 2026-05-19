from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, FileResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from services.music_service import LyriaService
import uuid
import os

app = FastAPI(title="Lyria 3 Music Generator", version="1.0.0")
templates = Jinja2Templates(directory="templates")
lyria = LyriaService()

# 생성된 음악 임시 저장 디렉터리
TEMP_DIR = "temp_audio"
os.makedirs(TEMP_DIR, exist_ok=True)

# 조성 목록
KEYS = ["C", "D", "E", "F", "G", "A", "B"]


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """메인 페이지: 음악 생성 폼 렌더링"""
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "result":  None,
            "error":   None,
            "keys":    KEYS,
        }
    )


@app.post("/generate", response_class=HTMLResponse)
async def generate(
    request: Request,
    prompt: str          = Form(...),
    duration: float      = Form(30.0),
    bpm: int             = Form(120),
    key: str             = Form("C"),
    scale: str           = Form("major"),
    instruments: str     = Form(""),
    mood: str            = Form(""),
    negative_prompt: str = Form(""),
):
    """음악 생성 요청 처리"""
    try:
        # 악기 목록 파싱 (쉼표 구분)
        inst_list = (
            [i.strip() for i in instruments.split(",") if i.strip()]
            if instruments else None
        )

        # 음악 생성
        wav_data, full_prompt = lyria.generate_arranged_music(
            base_prompt=prompt,
            instruments=inst_list,
            mood=mood or None,
            negative_prompt=negative_prompt or None,
            duration=duration,
            bpm=bpm,
        )

        # 임시 파일 저장
        file_id  = str(uuid.uuid4())[:8]
        filename = f"music_{file_id}.wav"
        filepath = os.path.join(TEMP_DIR, filename)

        with open(filepath, "wb") as f:
            f.write(wav_data)

        result = {
            "file":     filename,
            "prompt":   full_prompt,
            "duration": duration,
            "bpm":      bpm,
            "key":      key,
            "scale":    scale,
        }

        return templates.TemplateResponse(
            "index.html",
            {
                "request": request,
                "result":  result,
                "error":   None,
                "keys":    KEYS,
            }
        )

    except Exception as e:
        return templates.TemplateResponse(
            "index.html",
            {
                "request": request,
                "result":  None,
                "error":   str(e),
                "keys":    KEYS,
            }
        )


@app.get("/download/{filename}")
async def download_music(filename: str):
    """생성된 음악 파일 다운로드"""
    filepath = os.path.join(TEMP_DIR, filename)
    if not os.path.exists(filepath):
        return JSONResponse({"error": "파일을 찾을 수 없습니다."}, status_code=404)
    return FileResponse(
        filepath,
        media_type="audio/wav",
        filename=filename,
    )


@app.get("/history")
async def list_history():
    """생성된 음악 파일 목록 반환"""
    files = [
        f for f in os.listdir(TEMP_DIR)
        if f.endswith(".wav")
    ]
    files.sort(key=lambda f: os.path.getmtime(os.path.join(TEMP_DIR, f)), reverse=True)
    return {"files": files, "count": len(files)}


@app.delete("/history/{filename}")
async def delete_file(filename: str):
    """임시 파일 삭제"""
    filepath = os.path.join(TEMP_DIR, filename)
    if os.path.exists(filepath):
        os.remove(filepath)
        return {"deleted": filename}
    return JSONResponse({"error": "파일 없음"}, status_code=404)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
