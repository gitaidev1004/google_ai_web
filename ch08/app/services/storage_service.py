"""
8.4 Google Cloud Storage 업로드 및 공유 URL 생성 서비스
"""
import logging
import os
from typing import Optional

logger = logging.getLogger(__name__)


def upload_to_cloud(local_file_path: str, bucket_name: Optional[str] = None) -> Optional[str]:
    """
    로컬 최종 영상을 Google Cloud Storage에 업로드하고 공개 URL을 반환합니다.

    Args:
        local_file_path: 업로드할 로컬 파일 경로
        bucket_name:     GCS 버킷 이름 (None이면 환경 변수 사용)

    Returns:
        공개 접근 URL 또는 None
    """
    try:
        from google.cloud import storage

        bucket_name = bucket_name or os.getenv("GCS_BUCKET_NAME")
        if not bucket_name:
            raise ValueError("GCS_BUCKET_NAME 환경 변수가 설정되지 않았습니다.")

        client = storage.Client()
        bucket = client.bucket(bucket_name)

        blob_name = os.path.basename(local_file_path)
        blob = bucket.blob(f"final_contents/{blob_name}")

        blob.upload_from_filename(local_file_path)
        blob.make_public()

        public_url = blob.public_url
        logger.info(f"[Storage] 업로드 완료: {public_url}")
        return public_url

    except Exception as e:
        logger.error(f"[Storage] 클라우드 업로드 실패: {e}")
        return None


async def upload_to_cloud_async(
    local_file_path: str, bucket_name: Optional[str] = None
) -> Optional[str]:
    """비동기 래퍼."""
    import asyncio
    return await asyncio.to_thread(upload_to_cloud, local_file_path, bucket_name)
