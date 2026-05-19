import os
import time
import base64
from pathlib import Path
from dotenv import load_dotenv
import google.generativeai as genai
from google.generativeai import types

load_dotenv()

# API 키 설정
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))


def animate_image(image_path: str,
                  prompt: str = "",
                  duration_seconds: int = 5) -> str:
    """
    정적 이미지를 Veo를 이용해 동영상으로 변환합니다.

    Args:
        image_path: 입력 이미지 파일 경로
        prompt: 추가 지시 사항 (선택)
        duration_seconds: 동영상 길이 (5, 8, 또는 10)

    Returns:
        생성된 동영상 파일 경로
    """
    # 이미지 파일 읽기 및 base64 인코딩
    img_bytes = Path(image_path).read_bytes()
    img_b64 = base64.b64encode(img_bytes).decode("utf-8")

    # 이미지 확장자로 MIME 타입 결정
    ext = Path(image_path).suffix.lower()
    mime_map = {".jpg": "image/jpeg", ".jpeg": "image/jpeg",
               ".png": "image/png", ".webp": "image/webp"}
    mime_type = mime_map.get(ext, "image/jpeg")

    # Veo 모델 초기화
    model = genai.GenerativeModel("models/veo-2.0-generate-001")

    # 프롬프트 구성
    full_prompt = (
        f"Animate this image naturally. {prompt} "
        f"Duration: {duration_seconds} seconds. "
        "Create smooth, realistic motion that matches the scene."
    )

    # 동영상 생성 요청
    print(f"동영상 생성 중... (예상 시간: {duration_seconds * 10}초 내외)")
    response = model.generate_content(
        contents=[
            {"mime_type": mime_type, "data": img_b64},
            full_prompt,
        ],
        generation_config=types.GenerationConfig(
            response_mime_type="video/mp4"
        )
    )

    # 결과 동영상 저장
    output_path = Path(image_path).stem + "_animated.mp4"
    video_data = response.candidates[0].content.parts[0].inline_data.data
    Path(output_path).write_bytes(base64.b64decode(video_data))

    print(f"동영상 저장 완료: {output_path}")
    return output_path


if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("사용법: python veo_animate.py <이미지_경로> [프롬프트]")
        sys.exit(1)

    img = sys.argv[1]
    user_prompt = sys.argv[2] if len(sys.argv) > 2 else ""
    animate_image(img, user_prompt)
