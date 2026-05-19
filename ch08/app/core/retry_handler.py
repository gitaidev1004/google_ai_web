import logging
from functools import wraps
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
    before_sleep_log,
)

logger = logging.getLogger(__name__)

# google-genai SDK의 예외 처리
try:
    import google.api_core.exceptions as google_exceptions
    _RETRYABLE_EXCEPTION = google_exceptions.ResourceExhausted
except ImportError:
    # fallback: 일반 Exception 사용
    _RETRYABLE_EXCEPTION = Exception


google_api_retry = retry(
    stop=stop_after_attempt(5),
    wait=wait_exponential(multiplier=1, min=4, max=60),
    retry=retry_if_exception_type(_RETRYABLE_EXCEPTION),
    before_sleep=before_sleep_log(logger, logging.WARNING),
    reraise=True,
)


def safe_api_call(func, *args, **kwargs):
    """
    할당량 초과(429) 에러 발생 시 지수 백오프 알고리즘으로 자동 재시도하는
    안전한 API 호출 래퍼 함수입니다.
    """

    @google_api_retry
    def _call():
        return func(*args, **kwargs)

    return _call()


def retry_on_quota(func):
    """함수에 직접 적용할 수 있는 재시도 데코레이터."""

    @wraps(func)
    def wrapper(*args, **kwargs):
        return safe_api_call(func, *args, **kwargs)

    return wrapper
