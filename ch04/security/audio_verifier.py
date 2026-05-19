"""
security/audio_verifier.py
────────────────────────────────────────────────────
librosa 기반 스펙트럼 분석으로 딥페이크 오디오 여부를
판정하는 AudioVerifier 클래스.

설치:
    pip install librosa soundfile numpy

사용:
    verifier = AudioVerifier(threshold=0.6)
    result   = verifier.verify("sample.wav")
    print(result)
"""

import librosa
import numpy as np
from dataclasses import dataclass, field


@dataclass
class VerificationResult:
    """오디오 검증 결과를 담는 데이터 클래스"""
    is_suspicious: bool          # 의심 여부
    suspicion_score: float       # 0.0(정상) ~ 1.0(의심)
    verdict: str                 # '정상' 또는 '의심스러움'
    spectral_flux: float         # 스펙트럼 변화량
    mfcc_variance: float         # MFCC 분산 (음성 다양성)
    high_freq_ratio: float       # 8kHz 이상 고주파 에너지 비율
    num_silence_segments: int    # 유성 구간 수
    duration_seconds: float      # 오디오 길이 (초)
    sample_rate: int             # 샘플링 레이트

    def __str__(self) -> str:
        lines = [
            f"판정          : {self.verdict}",
            f"의심 점수     : {self.suspicion_score:.3f}  (임계값 기준)",
            f"오디오 길이   : {self.duration_seconds:.2f}초",
            f"샘플링 레이트 : {self.sample_rate} Hz",
            f"고주파 비율   : {self.high_freq_ratio:.4f}  (낮으면 AI 의심)",
            f"MFCC 분산     : {self.mfcc_variance:.3f}   (낮으면 단조로움)",
            f"스펙트럼 플럭스: {self.spectral_flux:.6f}",
            f"유성 구간 수  : {self.num_silence_segments}개",
        ]
        return "\n".join(lines)


class AudioVerifier:
    """
    오디오 파일을 분석하여 딥페이크 여부를 판정하는 클래스.

    분석 항목:
        1. 스펙트럼 플럭스  : 프레임 간 스펙트럼 변화량
        2. MFCC 분산       : 음성 특징의 다양성 (단조로우면 의심)
        3. 고주파 에너지 비율 : 8kHz 이상 (AI 생성 시 부족한 경향)
        4. 무음 구간 패턴   : 비정상적 패턴 감지

    주의:
        이 구현은 기초적인 휴리스틱 분석입니다.
        실제 서비스에서는 ASVspoof 등으로 훈련된
        ML 모델을 앙상블로 함께 사용하는 것을 권장합니다.
    """

    def __init__(self, threshold: float = 0.6):
        """
        Args:
            threshold: 의심 판정 기준값 (0.0 ~ 1.0).
                       낮을수록 더 많은 오디오를 의심으로 분류.
        """
        self.threshold = threshold

    def verify(self, audio_path: str) -> VerificationResult:
        """
        오디오 파일을 분석하여 딥페이크 여부를 판정합니다.

        Args:
            audio_path: 분석할 오디오 파일 경로 (.wav, .mp3 등)

        Returns:
            VerificationResult 데이터 클래스 인스턴스
        """
        # 오디오 로드
        y, sr = librosa.load(audio_path, sr=None)

        # ① 스펙트럼 플럭스: 프레임 간 스펙트럼 변화량
        stft = np.abs(librosa.stft(y))
        flux = float(np.mean(np.diff(stft, axis=1) ** 2))

        # ② MFCC 분산: 음성 특징의 다양성
        mfcc     = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=20)
        mfcc_var = float(np.var(mfcc, axis=1).mean())

        # ③ 고주파 에너지 비율 (8kHz 이상)
        freqs    = np.fft.rfftfreq(len(y), 1 / sr)
        fft      = np.abs(np.fft.rfft(y))
        hf_ratio = float(np.sum(fft[freqs > 8000]) / (np.sum(fft) + 1e-10))

        # ④ 무음 구간 분석
        intervals   = librosa.effects.split(y, top_db=30)
        n_segments  = len(intervals)

        # ⑤ 종합 의심 점수 계산
        score = 0.0
        if hf_ratio  < 0.05:  score += 0.35  # 고주파 부족 → AI 생성 특징
        if mfcc_var  < 5.0:   score += 0.30  # 단조로운 음성
        if flux      < 0.001: score += 0.20  # 거의 변화 없는 스펙트럼
        if n_segments < 3:    score += 0.15  # 무음 구간 너무 적음
        score = min(score, 1.0)

        return VerificationResult(
            is_suspicious       = (score >= self.threshold),
            suspicion_score     = round(score, 3),
            verdict             = "의심스러움" if score >= self.threshold else "정상",
            spectral_flux       = round(flux, 6),
            mfcc_variance       = round(mfcc_var, 3),
            high_freq_ratio     = round(hf_ratio, 4),
            num_silence_segments= n_segments,
            duration_seconds    = round(len(y) / sr, 2),
            sample_rate         = sr,
        )

    def verify_batch(self, audio_paths: list[str]) -> list[VerificationResult]:
        """
        여러 오디오 파일을 일괄 분석합니다.

        Args:
            audio_paths: 분석할 오디오 파일 경로 목록

        Returns:
            VerificationResult 목록
        """
        results = []
        for path in audio_paths:
            try:
                result = self.verify(path)
                results.append(result)
            except Exception as e:
                print(f"[오류] {path}: {e}")
        return results


# ── 단독 실행 예시 ─────────────────────────────────────────
if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("사용법: python audio_verifier.py <오디오_파일.wav>")
        sys.exit(1)

    verifier = AudioVerifier(threshold=0.6)
    result   = verifier.verify(sys.argv[1])

    print("=" * 50)
    print("🔍 오디오 진위 검증 결과")
    print("=" * 50)
    print(result)
    print("=" * 50)
