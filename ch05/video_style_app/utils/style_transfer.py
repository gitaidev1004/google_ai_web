"""
utils/style_transfer.py
────────────────────────
Gemini Imagen API를 활용하여 이미지 프레임에
스타일을 적용하는 유틸리티 모듈입니다.

각 프레임에 스타일 프롬프트를 적용하여 새로운 이미지를 생성합니다.
실패한 프레임은 원본을 유지하여 영상 연속성을 보장합니다.
"""

from google import genai
from google.genai import types
import os
import time


# 스타일 프리셋 딕셔너리
# 키: 스타일 식별자, 값: Imagen API에 전달할 스타일 프롬프트
STYLE_PRESETS = {
    "ghibli": (
        "Studio Ghibli animation style. Soft watercolor textures, warm and dreamy color palette, "
        "hand-drawn look with gentle outlines. Maintain the same composition and subjects. "
        "Miyazaki aesthetic."
    ),
    "vangogh": (
        "Vincent van Gogh oil painting style. Bold impasto brushstrokes, swirling dynamic patterns, "
        "vivid blues, yellows and greens. Post-impressionist technique. "
        "Preserve the original scene composition."
    ),
    "cyberpunk": (
        "Cyberpunk 2077 aesthetic. Neon lights in pink, cyan and purple, dark rainy atmosphere, "
        "futuristic urban environment, holographic overlays, high contrast shadows. "
        "Keep the subjects and composition."
    ),
    "noir": (
        "Classic film noir black and white photography. High contrast chiaroscuro lighting, "
        "deep shadows, 1940s cinematic look, grainy film texture. "
        "Dramatic and moody atmosphere."
    ),
    "watercolor": (
        "Soft watercolor painting style. Delicate washes of color, visible paper texture, "
        "bleeding edges, gentle gradients. Artistic and impressionistic. "
        "Preserve the original subjects."
    ),
    "anime": (
        "Japanese anime style illustration. Clean cel-shading, vibrant colors, "
        "crisp outlines, expressive character features. "
        "High quality anime production art style."
    ),
}


def apply_style_to_frame(
    client: genai.Client,
    frame_path: str,
    style_prompt: str,
    output_path: str,
    retries: int = 2,
) -> str:
    """
    단일 프레임에 스타일을 적용하여 저장합니다.

    Args:
        client: Gemini 클라이언트 객체
        frame_path: 원본 프레임 이미지 경로
        style_prompt: 적용할 스타일 프롬프트
        output_path: 저장할 출력 이미지 경로
        retries: 실패 시 재시도 횟수

    Returns:
        저장된 이미지 파일의 경로

    Raises:
        RuntimeError: 모든 재시도 실패 시
    """
    for attempt in range(retries + 1):
        try:
            # 원본 프레임을 바이트로 읽기
            with open(frame_path, "rb") as f:
                image_bytes = f.read()

            # Gemini Imagen API를 사용하여 스타일 적용
            # image_path를 참조 이미지로 전달하고 스타일 프롬프트로 변환
            image_part = types.Part.from_bytes(
                data=image_bytes, mime_type="image/jpeg"
            )

            response = client.models.generate_content(
                model="gemini-2.0-flash-exp-image-generation",
                contents=[
                    types.Content(
                        role="user",
                        parts=[
                            image_part,
                            types.Part.from_text(
                                f"Apply this style to the image: {style_prompt}. "
                                f"Keep the same composition, subjects and layout but transform "
                                f"the visual style completely."
                            ),
                        ],
                    )
                ],
                config=types.GenerateContentConfig(
                    response_modalities=["IMAGE", "TEXT"],
                ),
            )

            # 응답에서 이미지 파트 추출 및 저장
            for part in response.candidates[0].content.parts:
                if part.inline_data is not None:
                    with open(output_path, "wb") as f:
                        f.write(part.inline_data.data)
                    return output_path

            raise RuntimeError("이미지 파트가 응답에 없습니다.")

        except Exception as e:
            if attempt < retries:
                print(f"[StyleTransfer] 재시도 {attempt + 1}/{retries}: {e}")
                time.sleep(2)
            else:
                raise RuntimeError(
                    f"스타일 적용 실패 (모든 시도 소진): {e}"
                )

    return output_path  # 도달 불가 (mypy 대응)


def apply_style_batch(
    client: genai.Client,
    frame_paths: list,
    style_prompt: str,
    output_dir: str,
    progress_callback=None,
    api_delay: float = 0.5,
) -> list:
    """
    여러 프레임에 일괄적으로 스타일을 적용합니다.
    실패한 프레임은 원본 프레임 경로로 대체하여 영상 연속성을 유지합니다.

    Args:
        client: Gemini 클라이언트 객체
        frame_paths: 처리할 프레임 파일 경로 목록
        style_prompt: 적용할 스타일 프롬프트
        output_dir: 출력 이미지 저장 디렉터리
        progress_callback: 진행 상황 콜백 함수 (current, total)
        api_delay: API 호출 간 대기 시간 (초, 속도 제한 방지용)

    Returns:
        스타일이 적용된 프레임 경로 목록
    """
    os.makedirs(output_dir, exist_ok=True)
    styled_paths = []
    success_count = 0
    fallback_count = 0

    for i, frame_path in enumerate(frame_paths):
        fname = os.path.basename(frame_path)
        output_path = os.path.join(output_dir, f"styled_{fname}")

        try:
            result = apply_style_to_frame(
                client, frame_path, style_prompt, output_path
            )
            styled_paths.append(result)
            success_count += 1

        except Exception as e:
            # 실패 시 원본 프레임 사용 (fallback)
            print(f"[StyleTransfer] 프레임 {i} 실패, 원본 사용: {e}")
            styled_paths.append(frame_path)
            fallback_count += 1

        # 진행 상황 콜백 호출
        if progress_callback:
            progress_callback(i + 1, len(frame_paths))

        # API 속도 제한 방지 딜레이
        if i < len(frame_paths) - 1:
            time.sleep(api_delay)

    print(
        f"[StyleTransfer] 완료: 성공 {success_count}개, "
        f"원본 대체 {fallback_count}개"
    )
    return styled_paths
