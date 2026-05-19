import base64
import json
from pathlib import Path
import google.generativeai as genai


ANALYSIS_PROMPT = """
Analyze the face in this image and provide a detailed description
in JSON format with the following fields:

{
  "estimated_age": <estimated current age as integer>,
  "gender": "<male|female|unknown>",
  "skin_tone": "<description of skin tone>",
  "face_shape": "<oval|round|square|heart|oblong>",
  "distinctive_features": ["<feature1>", "<feature2>", ...],
  "hair": "<description of hair>",
  "ethnicity_cues": "<general description without stereotyping>",
  "lighting": "<description of lighting in photo>",
  "photo_style": "<selfie|portrait|candid|professional>"
}

Return ONLY the JSON object, no other text.
"""


def analyze_face(image_path: str) -> dict:
    """
    Gemini를 사용하여 얼굴 이미지를 분석합니다.

    Args:
        image_path: 분석할 이미지 파일 경로

    Returns:
        얼굴 특징을 담은 딕셔너리
    """
    model = genai.GenerativeModel("gemini-1.5-pro")

    img_bytes = Path(image_path).read_bytes()
    img_b64 = base64.b64encode(img_bytes).decode("utf-8")
    ext = Path(image_path).suffix.lower().lstrip(".")
    if ext == "jpg":
        ext = "jpeg"

    response = model.generate_content([
        {"mime_type": f"image/{ext}", "data": img_b64},
        ANALYSIS_PROMPT,
    ])

    # JSON 파싱
    text = response.text.strip()
    # 마크다운 코드 블록 제거
    if text.startswith("```"):
        text = text.split("```")[1]
        if text.startswith("json"):
            text = text[4:]

    return json.loads(text.strip())
