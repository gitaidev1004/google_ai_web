"""
utils/veo_client.py
────────────────────
Veo API 호출을 추상화한 클라이언트 래퍼 모듈입니다.
텍스트 기반 생성과 이미지 기반 생성(Animate and Image)을 모두 지원합니다.
"""

from google import genai
from PIL import Image
import time
import os


def generate_video_from_text(
    client: genai.Client,
    prompt: str,
    output_path: str,
    model: str = "veo-3.1-generate-preview",
    timeout: int = 600,
    poll_interval: int = 10,
) -> str:
    """
    텍스트 프롬프트로 비디오를 생성하고 로컬에 저장합니다 (동기 폴링).

    Args:
        client: Gemini 클라이언트 객체
        prompt: 비디오 생성 프롬프트
        output_path: 저장할 파일 경로 (.mp4)
        model: 사용할 Veo 모델명
        timeout: 최대 대기 시간 (초)
        poll_interval: 폴링 간격 (초)

    Returns:
        저장된 파일의 경로

    Raises:
        TimeoutError: 타임아웃 초과 시
        RuntimeError: 생성 실패 시
    """
    print(f"[Veo] 텍스트 기반 비디오 생성 시작: {prompt[:60]}...")
    operation = client.models.generate_videos(model=model, prompt=prompt)
    start = time.time()

    while not operation.done:
        elapsed = time.time() - start
        if elapsed > timeout:
            raise TimeoutError(f"비디오 생성 타임아웃 ({timeout}초 초과)")
        print(f"[Veo] 생성 중... {int(elapsed)}초 경과")
        time.sleep(poll_interval)
        operation = client.operations.get(operation.name)

    if not operation.response.generated_videos:
        raise RuntimeError("비디오가 생성되지 않았습니다.")

    video = operation.response.generated_videos[0]
    client.files.download(file=video.video)
    video.video.save(output_path)
    print(f"[Veo] 저장 완료: {output_path}")
    return output_path


def generate_video_from_image(
    client: genai.Client,
    prompt: str,
    image_path: str,
    output_path: str,
    model: str = "veo-3.1-generate-preview",
    timeout: int = 600,
    poll_interval: int = 10,
) -> str:
    """
    이미지를 첫 프레임으로 하는 비디오를 생성합니다 (Animate and Image).

    Args:
        client: Gemini 클라이언트 객체
        prompt: 움직임을 설명하는 텍스트 프롬프트
        image_path: 첫 프레임으로 사용할 이미지 파일 경로
        output_path: 저장할 파일 경로 (.mp4)
        model: 사용할 Veo 모델명
        timeout: 최대 대기 시간 (초)
        poll_interval: 폴링 간격 (초)

    Returns:
        저장된 파일의 경로
    """
    print(f"[Veo] 이미지 기반 비디오 생성 시작: {os.path.basename(image_path)}")
    image = Image.open(image_path)

    operation = client.models.generate_videos(
        model=model,
        prompt=prompt,
        image=image,
    )
    start = time.time()

    while not operation.done:
        elapsed = time.time() - start
        if elapsed > timeout:
            raise TimeoutError(f"비디오 생성 타임아웃 ({timeout}초 초과)")
        print(f"[Veo] 생성 중... {int(elapsed)}초 경과")
        time.sleep(poll_interval)
        operation = client.operations.get(operation.name)

    if not operation.response.generated_videos:
        raise RuntimeError("비디오가 생성되지 않았습니다.")

    video = operation.response.generated_videos[0]
    client.files.download(file=video.video)
    video.video.save(output_path)
    print(f"[Veo] 저장 완료: {output_path}")
    return output_path
