import base64
import json
from pathlib import Path
import google.generativeai as genai


def identify_location(image_path: str) -> dict:
    """
    여행지 사진에서 장소를 인식하고 정보를 추출합니다.

    Returns:
        {"location": str, "country": str, "confidence": float,
         "landmarks": list, "search_query": str}
    """
    model = genai.GenerativeModel("gemini-1.5-pro")

    img_bytes = Path(image_path).read_bytes()
    img_b64 = base64.b64encode(img_bytes).decode("utf-8")
    ext = Path(image_path).suffix.lower().lstrip(".")
    if ext == "jpg":
        ext = "jpeg"

    prompt = """
    이 여행지 사진을 분석하여 JSON으로 반환하세요:
    {
      "location": "장소명 (한국어)",
      "location_en": "Location name (English)",
      "country": "국가명",
      "city": "도시명",
      "landmarks": ["랜드마크1", "랜드마크2"],
      "confidence": 0.0~1.0,
      "search_query": "RAG 검색에 사용할 한국어 검색어"
    }
    JSON만 반환, 다른 텍스트 없이.
    """

    response = model.generate_content([
        {"mime_type": f"image/{ext}", "data": img_b64},
        prompt,
    ])
    text = response.text.strip()
    if "```" in text:
        text = text.split("```")[1]
        if text.startswith("json"):
            text = text[4:]
    return json.loads(text.strip())
