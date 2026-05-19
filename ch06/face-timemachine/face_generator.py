import os
import base64
import vertexai
from vertexai.preview.vision_models import ImageGenerationModel
from dotenv import load_dotenv

load_dotenv()

vertexai.init(
    project=os.getenv("GOOGLE_CLOUD_PROJECT"),
    location=os.getenv("GOOGLE_CLOUD_LOCATION", "us-central1")
)


def build_age_prompt(face_info: dict, target_age: int) -> str:
    """얼굴 분석 결과를 바탕으로 나이 변환 프롬프트를 생성합니다."""
    features = ", ".join(face_info.get("distinctive_features", []))
    return (
        f"Portrait photo of a {face_info['gender']} person "
        f"at exactly {target_age} years old. "
        f"Skin tone: {face_info['skin_tone']}. "
        f"Face shape: {face_info['face_shape']}. "
        f"Distinctive features: {features}. "
        f"Hair: {face_info['hair']}. "
        f"Lighting: {face_info['lighting']}. "
        f"Style: professional portrait, highly realistic, "
        f"photorealistic, 8K quality, natural expression."
    )


def generate_aged_face(face_info: dict,
                       target_age: int,
                       output_path: str) -> str:
    """
    Imagen을 사용하여 나이 변환된 얼굴을 생성합니다.

    Args:
        face_info: analyze_face()의 반환값
        target_age: 목표 나이 (0~100)
        output_path: 출력 이미지 저장 경로

    Returns:
        저장된 이미지 파일 경로
    """
    model = ImageGenerationModel.from_pretrained("imagen-3.0-generate-001")
    prompt = build_age_prompt(face_info, target_age)

    print(f"생성 프롬프트: {prompt[:100]}...")

    images = model.generate_images(
        prompt=prompt,
        number_of_images=1,
        aspect_ratio="1:1",
        safety_filter_level="block_few",
        person_generation="allow_adult",
    )

    images[0].save(location=output_path, include_generation_parameters=False)
    return output_path
