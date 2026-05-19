import base64
import json
from pathlib import Path
import google.generativeai as genai


FOOD_ANALYSIS_PROMPT = """
You are a professional nutritionist and food recognition expert.
Analyze the food in this image and return a JSON response:

{
  "foods": [
    {
      "name_ko": "<한국어 음식명>",
      "name_en": "<English food name>",
      "estimated_weight_g": <추정 중량(g)>,
      "calories_kcal": <칼로리(kcal)>,
      "nutrition": {
        "carbohydrate_g": <탄수화물(g)>,
        "protein_g": <단백질(g)>,
        "fat_g": <지방(g)>,
        "fiber_g": <식이섬유(g)>,
        "sodium_mg": <나트륨(mg)>,
        "sugar_g": <당류(g)>
      },
      "confidence": <인식 신뢰도 0.0~1.0>
    }
  ],
  "total_calories": <전체 칼로리 합계>,
  "meal_type": "<breakfast|lunch|dinner|snack>",
  "cuisine_type": "<Korean|Japanese|Western|Chinese|etc>",
  "health_score": <건강점수 1~10>,
  "notes": "<특이사항 또는 분석 메모>"
}

Be as accurate as possible based on visual estimation.
Return ONLY the JSON, no extra text.
"""


def analyze_food(image_path: str) -> dict:
    """
    음식 이미지를 분석하여 영양 정보를 반환합니다.

    Args:
        image_path: 음식 이미지 파일 경로

    Returns:
        영양 분석 결과 딕셔너리
    """
    model = genai.GenerativeModel(
        "gemini-1.5-pro",
        generation_config={"temperature": 0.1}  # 낮은 temperature로 일관성 확보
    )

    img_bytes = Path(image_path).read_bytes()
    img_b64 = base64.b64encode(img_bytes).decode("utf-8")
    ext = Path(image_path).suffix.lower().lstrip(".")
    if ext == "jpg":
        ext = "jpeg"

    response = model.generate_content([
        {"mime_type": f"image/{ext}", "data": img_b64},
        FOOD_ANALYSIS_PROMPT,
    ])

    text = response.text.strip()
    if "```" in text:
        text = text.split("```")[1]
        if text.startswith("json"):
            text = text[4:]

    result = json.loads(text.strip())
    return result
