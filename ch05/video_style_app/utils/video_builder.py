"""
utils/video_builder.py
───────────────────────
스타일이 적용된 프레임 이미지들을 비디오로 재조합하는 모듈입니다.
OpenCV VideoWriter를 활용하여 프레임 시퀀스를 MP4 파일로 변환합니다.
"""

import cv2
import os


def build_video_from_frames(
    frame_paths: list,
    output_path: str,
    fps: float = 24.0,
    width: int = 1280,
    height: int = 720,
    codec: str = "mp4v",
) -> str:
    """
    프레임 이미지 목록으로 비디오 파일을 생성합니다.

    Args:
        frame_paths: 프레임 이미지 파일 경로 목록 (순서대로)
        output_path: 출력 비디오 파일 경로 (.mp4)
        fps: 초당 프레임 수 (원본의 effective_fps 값을 권장)
        width: 출력 비디오 너비 (픽셀)
        height: 출력 비디오 높이 (픽셀)
        codec: 비디오 코덱 (기본: mp4v)

    Returns:
        생성된 비디오 파일의 경로

    Raises:
        ValueError: 프레임 목록이 비어 있을 때
        RuntimeError: VideoWriter 초기화 실패 시
    """
    if not frame_paths:
        raise ValueError("프레임 목록이 비어 있습니다.")

    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)

    fourcc = cv2.VideoWriter_fourcc(*codec)
    writer = cv2.VideoWriter(output_path, fourcc, fps, (width, height))

    if not writer.isOpened():
        raise RuntimeError(
            f"VideoWriter를 초기화할 수 없습니다: {output_path}"
        )

    written_count = 0
    skipped_count = 0

    for frame_path in frame_paths:
        if not os.path.exists(frame_path):
            print(f"[VideoBuilder] 경고: 프레임 없음 (건너뜀): {frame_path}")
            skipped_count += 1
            continue

        frame = cv2.imread(frame_path)
        if frame is None:
            print(f"[VideoBuilder] 경고: 이미지 읽기 실패 (건너뜀): {frame_path}")
            skipped_count += 1
            continue

        # 해상도가 다를 경우 지정 크기로 리사이즈
        if frame.shape[1] != width or frame.shape[0] != height:
            frame = cv2.resize(frame, (width, height), interpolation=cv2.INTER_LANCZOS4)

        writer.write(frame)
        written_count += 1

    writer.release()

    duration = written_count / fps if fps > 0 else 0
    print(
        f"[VideoBuilder] 완료: {output_path}\n"
        f"  작성: {written_count}프레임, 건너뜀: {skipped_count}프레임\n"
        f"  재생 시간: {duration:.1f}초 @ {fps:.1f}fps"
    )

    return output_path
