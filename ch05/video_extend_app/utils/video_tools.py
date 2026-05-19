"""
utils/video_tools.py
─────────────────────
비디오 프레임 추출 및 클립 병합 유틸리티 모듈입니다.
OpenCV와 FFmpeg를 활용합니다.
"""

import cv2
import subprocess
import os
import tempfile


# ──────────────────────────────────────────────────────────────
# 프레임 추출 함수
# ──────────────────────────────────────────────────────────────

def extract_last_frame(video_path: str, output_path: str) -> str:
    """
    비디오 파일에서 마지막 프레임을 추출하여 이미지로 저장합니다.
    비디오 연장(Extend) 시 다음 클립의 첫 프레임으로 활용합니다.

    Args:
        video_path: 원본 비디오 파일 경로
        output_path: 저장할 이미지 파일 경로 (.jpg 또는 .png)

    Returns:
        저장된 이미지 파일의 경로

    Raises:
        ValueError: 비디오를 열 수 없을 때
        RuntimeError: 프레임을 읽을 수 없을 때
    """
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise ValueError(f"비디오를 열 수 없습니다: {video_path}")

    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    if total_frames <= 0:
        raise RuntimeError("비디오에서 프레임 수를 읽을 수 없습니다.")

    # 마지막 프레임으로 이동 (인덱스: 0-based이므로 total-1)
    cap.set(cv2.CAP_PROP_POS_FRAMES, total_frames - 1)
    ret, frame = cap.read()
    cap.release()

    if not ret:
        raise RuntimeError("마지막 프레임을 읽을 수 없습니다.")

    cv2.imwrite(output_path, frame)
    print(f"[VideoTools] 마지막 프레임 저장: {output_path}")
    return output_path


def extract_first_frame(video_path: str, output_path: str) -> str:
    """
    비디오 파일에서 첫 번째 프레임을 추출합니다.
    루프 비디오 생성 시 활용합니다.

    Args:
        video_path: 원본 비디오 파일 경로
        output_path: 저장할 이미지 파일 경로

    Returns:
        저장된 이미지 파일의 경로
    """
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise ValueError(f"비디오를 열 수 없습니다: {video_path}")

    ret, frame = cap.read()
    cap.release()

    if not ret:
        raise RuntimeError("첫 번째 프레임을 읽을 수 없습니다.")

    cv2.imwrite(output_path, frame)
    print(f"[VideoTools] 첫 번째 프레임 저장: {output_path}")
    return output_path


def get_video_info(video_path: str) -> dict:
    """
    비디오 파일의 메타데이터를 반환합니다.

    Returns:
        {fps, width, height, total_frames, duration_sec}
    """
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise ValueError(f"비디오를 열 수 없습니다: {video_path}")

    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    cap.release()

    return {
        "fps": fps,
        "width": width,
        "height": height,
        "total_frames": total_frames,
        "duration_sec": total_frames / fps if fps > 0 else 0,
    }


# ──────────────────────────────────────────────────────────────
# 클립 병합 함수
# ──────────────────────────────────────────────────────────────

def merge_videos_ffmpeg(clip_paths: list, output_path: str) -> str:
    """
    FFmpeg를 사용하여 여러 비디오 클립을 하나로 병합합니다.
    클립 간 화면 전환 없이 순서대로 이어 붙입니다.

    Args:
        clip_paths: 병합할 비디오 파일 경로 목록 (순서대로)
        output_path: 출력 파일 경로 (.mp4)

    Returns:
        병합된 파일의 경로

    Raises:
        FileNotFoundError: FFmpeg가 설치되지 않은 경우
        RuntimeError: FFmpeg 실행 실패 시
    """
    if not clip_paths:
        raise ValueError("병합할 클립 목록이 비어 있습니다.")

    # FFmpeg concat 리스트 파일 생성 (임시 파일)
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".txt", delete=False, encoding="utf-8"
    ) as f:
        concat_file = f.name
        for path in clip_paths:
            abs_path = os.path.abspath(path)
            f.write(f"file '{abs_path}'\n")

    try:
        cmd = [
            "ffmpeg", "-y",
            "-f", "concat",
            "-safe", "0",
            "-i", concat_file,
            "-c", "copy",
            output_path,
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)

        if result.returncode != 0:
            raise RuntimeError(
                f"FFmpeg 병합 오류:\n{result.stderr}"
            )

        print(f"[VideoTools] 클립 병합 완료: {output_path} ({len(clip_paths)}개 클립)")
        return output_path

    finally:
        os.remove(concat_file)


def merge_videos_opencv(clip_paths: list, output_path: str) -> str:
    """
    OpenCV를 사용하여 비디오 클립을 병합합니다.
    FFmpeg가 없는 환경에서 사용합니다.
    (첫 번째 클립의 fps/해상도를 기준으로 합니다.)

    Args:
        clip_paths: 병합할 비디오 파일 경로 목록
        output_path: 출력 파일 경로

    Returns:
        병합된 파일의 경로
    """
    if not clip_paths:
        raise ValueError("병합할 클립 목록이 비어 있습니다.")

    # 첫 번째 클립에서 기준 정보 추출
    first_info = get_video_info(clip_paths[0])
    fps = first_info["fps"] or 24.0
    width = first_info["width"]
    height = first_info["height"]

    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    writer = cv2.VideoWriter(output_path, fourcc, fps, (width, height))

    total_written = 0
    for clip_path in clip_paths:
        cap = cv2.VideoCapture(clip_path)
        if not cap.isOpened():
            print(f"[VideoTools] 경고: 클립을 열 수 없습니다: {clip_path}")
            continue
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            # 해상도가 다를 경우 리사이즈
            if frame.shape[1] != width or frame.shape[0] != height:
                frame = cv2.resize(frame, (width, height))
            writer.write(frame)
            total_written += 1
        cap.release()

    writer.release()
    print(f"[VideoTools] 병합 완료: {output_path} ({total_written}프레임)")
    return output_path
