"""
8.1 Nano Banana (Imagen / Gemini Image) 이미지 생성·편집 서비스
"""
import asyncio
import io
import logging
import os
from pathlib import Path
from typing import Optional

from PIL import Image

logger = logging.getLogger(__name__)
OUTPUTS_DIR = Path("static/outputs")
OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------------
# 헬퍼
# ---------------------------------------------------------------------------

def _get_client():
    from app.core.ai_client import get_image_client
    return get_image_client()


def _save_pil(img: Image.Image, filename: str) -> str:
    path = OUTPUTS_DIR / filename
    img.save(path)
    return str(path)


# ---------------------------------------------------------------------------
# (1) 기본 이미지 생성
# ---------------------------------------------------------------------------

def generate_custom_image(prompt: str, ratio: str = "1:1") -> Optional[str]:
    """
    Nano Banana(Imagen) 모델로 이미지를 생성하고 파일 경로를 반환합니다.
    API 키가 없거나 오류 발생 시 None을 반환합니다.
    """
    try:
        from google.genai import types

        client = _get_client()
        config = types.GenerateImagesConfig(
            number_of_images=1,
            aspect_ratio=ratio,
            safety_filter_level="BLOCK_MEDIUM_AND_ABOVE",
            output_mime_type="image/png",
        )
        response = client.models.generate_images(
            model="imagen-3.0-generate-002",
            prompt=prompt,
            config=config,
        )
        img = response.generated_images[0].image
        pil_img = Image.open(io.BytesIO(img.image_bytes))
        filename = f"image_{os.urandom(4).hex()}.png"
        return _save_pil(pil_img, filename)
    except Exception as e:
        logger.error(f"[ImageService] 이미지 생성 실패: {e}")
        return None


async def generate_custom_image_async(prompt: str, ratio: str = "1:1") -> Optional[str]:
    """비동기 래퍼 – asyncio 파이프라인에서 사용됩니다."""
    return await asyncio.to_thread(generate_custom_image, prompt, ratio)


# ---------------------------------------------------------------------------
# (2) 인페인팅 (Inpainting)
# ---------------------------------------------------------------------------

def edit_image_part(
    original_img_path: str, mask_img_path: str, prompt: str
) -> Optional[str]:
    """
    원본 이미지의 마스크 영역을 프롬프트 내용으로 교체합니다.
    """
    try:
        from google.genai import types

        client = _get_client()
        original = Image.open(original_img_path)
        mask = Image.open(mask_img_path)

        response = client.models.edit_image(
            model="imagen-3.0-capability-001",
            prompt=prompt,
            base_image=original,
            mask_image=mask,
            config=types.EditImageConfig(edit_mode="INPAINTING_INSERT"),
        )
        result_img = response.generated_images[0].image
        pil_img = Image.open(io.BytesIO(result_img.image_bytes))
        filename = f"inpaint_{os.urandom(4).hex()}.png"
        return _save_pil(pil_img, filename)
    except Exception as e:
        logger.error(f"[ImageService] 인페인팅 실패: {e}")
        return None


# ---------------------------------------------------------------------------
# (3) 멀티이미지 합성 (Composition)
# ---------------------------------------------------------------------------

def compose_images(
    subject_path: str, background_path: str, prompt: str
) -> Optional[str]:
    """
    피사체 이미지와 배경 이미지를 결합하여 새로운 합성 이미지를 생성합니다.
    """
    try:
        from google.genai import types

        client = _get_client()
        subject_img = Image.open(subject_path)
        bg_img = Image.open(background_path)

        contents = [prompt, subject_img, bg_img]
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=contents,
            config=types.GenerateContentConfig(
                response_modalities=["IMAGE", "TEXT"]
            ),
        )
        for part in response.candidates[0].content.parts:
            if hasattr(part, "inline_data") and part.inline_data:
                pil_img = Image.open(io.BytesIO(part.inline_data.data))
                filename = f"compose_{os.urandom(4).hex()}.png"
                return _save_pil(pil_img, filename)
        logger.warning("[ImageService] 합성 결과에서 이미지를 찾을 수 없습니다.")
        return None
    except Exception as e:
        logger.error(f"[ImageService] 이미지 합성 실패: {e}")
        return None


# ---------------------------------------------------------------------------
# (4) 스타일 변환
# ---------------------------------------------------------------------------

def generate_styled_image(
    style_reference_path: str, target_prompt: str
) -> Optional[str]:
    """
    참조 이미지의 화풍(스타일)을 유지하면서 target_prompt 내용을 생성합니다.
    """
    try:
        from google.genai import types

        client = _get_client()
        ref_img = Image.open(style_reference_path)

        response = client.models.generate_images(
            model="imagen-3.0-generate-002",
            prompt=target_prompt,
            config=types.GenerateImagesConfig(
                number_of_images=1,
                reference_images=[ref_img],
            ),
        )
        result = response.generated_images[0].image
        pil_img = Image.open(io.BytesIO(result.image_bytes))
        filename = f"style_{os.urandom(4).hex()}.png"
        return _save_pil(pil_img, filename)
    except Exception as e:
        logger.error(f"[ImageService] 스타일 변환 실패: {e}")
        return None


# ---------------------------------------------------------------------------
# (5) 일관성 유지 생성 (Subject Consistency)
# ---------------------------------------------------------------------------

def generate_consistent_subject(
    reference_path: str, new_context_prompt: str
) -> Optional[str]:
    """
    참조 이미지 속 인물/제품의 외형을 유지하면서 새로운 환경에 배치합니다.
    """
    try:
        from google.genai import types

        client = _get_client()
        ref_img = Image.open(reference_path)

        reference = types.ReferenceImage(
            image=ref_img,
            reference_type="SUBJECT",
        )
        config = types.GenerateImagesConfig(
            reference_images=[reference],
            number_of_images=1,
        )
        response = client.models.generate_images(
            model="gemini-3-pro-image-preview",
            prompt=f"A photo of the subject [1] {new_context_prompt}",
            config=config,
        )
        result = response.generated_images[0].image
        pil_img = Image.open(io.BytesIO(result.image_bytes))
        filename = f"consistent_{os.urandom(4).hex()}.png"
        return _save_pil(pil_img, filename)
    except Exception as e:
        logger.error(f"[ImageService] 일관성 생성 실패: {e}")
        return None


# ---------------------------------------------------------------------------
# Pipeline alias
# ---------------------------------------------------------------------------

async def generate_assets(scenario: str) -> Optional[str]:
    """파이프라인에서 호출되는 통합 이미지 생성 함수."""
    return await generate_custom_image_async(scenario)
