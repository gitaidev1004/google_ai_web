"""
utils/frame_extractor.py
─────────────────────────
비디오 파일에서 프레임을 추출하는 유틸리티 모듈입니다.
sample_rate 파라미터로 프레임 샘플링 비율을 조절하여
처리 시간과 품질의 균형을 맞출 수 있습니다.
"""

import cv2
import os


def extract_frames(
    video_path: str,
    output_dir: str,
    sample_rate: int = 1,
    max_frames: int = 200,
) -> dict:
    """
    비디오에서 프레임을 추출하여 이미지로 저장합니다.

    Args:
        video_path: 원본 비디오 파일 경로
        output_dir: 추출된 프레임을 저장할 디렉터리
        sample_rate: 몇 프레임마다 하나를 추출할지 (1=모든 프레임, 3=1/3만 추출)
        max_frames: 최대 추출 프레임 수 (처리 시간 제한용)

    Returns:
        {
            fps: 원본 FPS,
            total_frames: 원본 전체 프레임 수,
            extracted: 추출된 프레임 수,
            width: 비디오 너비,
            height: 비디오 높이,
            frame_paths: 저장된 프레임 파일 경로 목록
        }
    """
    os.makedirs(output_dir, exist_ok=True)

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise ValueError(f"비디오를 열 수 없습니다: {video_path}")

    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    frame_paths = []
    frame_idx = 0
    saved_idx = 0

    print(f"[FrameExtractor] 추출 시작: {os.path.basename(video_path)}")
    print(f"  총 {total_frames}프레임, {fps:.1f}fps, {width}x{height}")
    print(f"  샘플링: {sample_rate}프레임마다 1개 추출 (최대 {max_frames}개)")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        if frame_idx % sample_rate == 0:
            if saved_idx >= max_frames:
                print(f"[FrameExtractor] 최대 프레임 수({max_frames}) 도달. 중단.")
                break

            frame_filename = f"frame_{saved_idx:05d}.jpg"
            frame_path = os.path.join(output_dir, frame_filename)
            cv2.imwrite(frame_path, frame, [cv2.IMWRITE_JPEG_QUALITY, 90])
            frame_paths.append(frame_path)
            saved_idx += 1

        frame_idx += 1

    cap.release()

    print(f"[FrameExtractor] 추출 완료: {saved_idx}개 프레임 → {output_dir}")

    return {
        "fps": fps,
        "total_frames": total_frames,
        "extracted": saved_idx,
        "width": width,
        "height": height,
        "frame_paths": frame_paths,
        "effective_fps": fps / sample_rate,  # 최종 영상의 실효 FPS
    }
