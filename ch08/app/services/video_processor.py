"""
8.4 MoviePy 기반 영상 + 나레이션 + BGM 합성 서비스
"""
import logging
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)
OUTPUTS_DIR = Path("static/outputs")
OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)


def create_final_video(
    video_path: str,
    narration_path: str,
    bgm_path: Optional[str],
    output_name: str,
) -> Optional[str]:
    """
    영상, 나레이션, 배경음악을 합성하여 최종 MP4 파일을 생성합니다.

    Args:
        video_path:      원본 비디오 파일 경로
        narration_path:  나레이션 오디오 파일 경로
        bgm_path:        배경음악 파일 경로 (선택, None이면 나레이션만 사용)
        output_name:     출력 파일명 (확장자 제외)

    Returns:
        최종 MP4 파일 경로 또는 None
    """
    try:
        from moviepy.editor import (
            AudioFileClip,
            CompositeAudioClip,
            VideoFileClip,
        )

        # 1. 자산 로드
        video_clip = VideoFileClip(video_path)
        narration_audio = AudioFileClip(narration_path)

        # 2. 오디오 합성
        if bgm_path:
            bgm_audio = (
                AudioFileClip(bgm_path)
                .volumex(0.15)
                .set_duration(video_clip.duration)
            )
            final_audio = CompositeAudioClip([narration_audio, bgm_audio])
        else:
            final_audio = narration_audio

        # 3. 영상에 오디오 합성
        final_video = video_clip.set_audio(final_audio)

        # 4. 인코딩 및 저장
        output_path = str(OUTPUTS_DIR / f"{output_name}.mp4")
        final_video.write_videofile(
            output_path,
            codec="libx264",
            audio_codec="aac",
            logger=None,  # moviepy 내부 로그 억제
        )

        # 5. 메모리 해제
        video_clip.close()
        narration_audio.close()
        if bgm_path:
            bgm_audio.close()

        logger.info(f"[VideoProcessor] 최종 영상 생성 완료: {output_path}")
        return output_path

    except Exception as e:
        logger.error(f"[VideoProcessor] 합성 오류: {e}")
        return None
