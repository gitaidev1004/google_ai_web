# 5장 비디오 생성형 AI 서비스 개발 — 전체 소스 코드

> 📘 **구글 AI를 활용한 생성형 AI 서비스 개발** 교재 5장 실습 코드 모음

---

## 📁 프로젝트 구조

```
ch5_source/
├── veo_video_app/          # 5.1 Veo 비디오 생성 웹 앱
├── share_screen_app/       # 5.2 화면 인식(Share Screen) 시뮬레이터
├── video_extend_app/       # 5.3 비디오 연장(Video Loop & Extend)
└── video_style_app/        # 5.4 비디오 스타일 전이(Video-to-Video)
```

---

## 🔑 공통 준비 사항

### 1. Google Gemini API 키 발급
1. [Google AI Studio](https://aistudio.google.com) 접속
2. 상단 메뉴 → **[Get API key]** 클릭
3. 새 프로젝트에서 API 키 생성 및 복사

### 2. 각 프로젝트의 `.env` 파일 설정
각 프로젝트 폴더 안의 `.env.example` 파일을 `.env`로 복사하고 API 키를 입력합니다.

```bash
cp .env.example .env
# .env 파일을 열어 YOUR_GEMINI_API_KEY_HERE 를 실제 키로 교체
```

### 3. Python 버전
- **Python 3.10 이상** 권장 (교재 기준: Python 3.12)

### 4. FFmpeg 설치 (5.3 video_extend_app에서 사용)
```bash
# Ubuntu / Debian
sudo apt-get install ffmpeg

# macOS (Homebrew)
brew install ffmpeg

# Windows
# https://ffmpeg.org/download.html 에서 다운로드 후 PATH 등록
```

---

## 🚀 각 프로젝트 실행 방법

---

### 5.1 `veo_video_app` — Veo 비디오 생성기

**기능**: 텍스트 프롬프트를 입력하면 Veo 3.1 모델이 비디오를 비동기 생성합니다.

```bash
cd veo_video_app

# 환경 설정
cp .env.example .env
# .env에 API 키 입력

# 패키지 설치
pip install -r requirements.txt

# 서버 실행
python main.py

# 브라우저 접속
# http://127.0.0.1:8000
```

**주요 파일**:
| 파일 | 설명 |
|------|------|
| `main.py` | FastAPI 서버, Veo API 연동, 비동기 폴링 로직 |
| `templates/index.html` | Bootstrap 5 기반 비디오 생성 UI |
| `static/` | 생성된 MP4 파일 저장 디렉터리 |

**동작 흐름**:
```
사용자 프롬프트 입력
    → POST /generate
    → Veo API 호출 (Operation 반환)
    → 백그라운드 폴링 (10초 간격)
    → 완료 시 static/ 에 MP4 저장
    → 페이지에서 비디오 재생 및 다운로드
```

---

### 5.2 `share_screen_app` — 화면 인식 시뮬레이터

**기능**: 스크린샷 이미지를 업로드하면 Gemini 2.5 Flash가 화면을 분석하고 질문에 답변합니다.

```bash
cd share_screen_app

# 환경 설정
cp .env.example .env
# .env에 API 키 입력

# 패키지 설치
pip install -r requirements.txt

# 서버 실행
python main.py

# 브라우저 접속
# http://127.0.0.1:8000
```

**주요 파일**:
| 파일 | 설명 |
|------|------|
| `main.py` | FastAPI 서버, Gemini 멀티모달 API 연동 |
| `templates/index.html` | 이미지 업로드 + 분석 결과 UI |

**동작 흐름**:
```
스크린샷 업로드 + 질문 입력
    → POST /analyze_screen
    → PIL Image 변환
    → Gemini 2.5 Flash API 호출 (텍스트 + 이미지)
    → 분석 결과 렌더링
```

**활용 예시**:
- 에러 메시지 화면 → "이 에러의 원인과 해결 방법을 알려주세요."
- 코드 에디터 화면 → "이 코드의 문제점을 찾아주세요."
- 데이터 차트 화면 → "이 데이터에서 주요 트렌드를 분석해주세요."

---

### 5.3 `video_extend_app` — 비디오 연장 (Video Loop & Extend)

**기능**: 마스터 프롬프트를 기반으로 여러 클립을 순차 생성하고 하나의 긴 영상으로 병합합니다.

```bash
cd video_extend_app

# 환경 설정
cp .env.example .env
# .env에 API 키 입력

# 패키지 설치
pip install -r requirements.txt

# (권장) FFmpeg 설치
# sudo apt-get install ffmpeg  또는  brew install ffmpeg

# 서버 실행
python main.py

# 브라우저 접속
# http://127.0.0.1:8000
```

**주요 파일**:
| 파일 | 설명 |
|------|------|
| `main.py` | FastAPI 서버, 비디오 연장 파이프라인 |
| `utils/veo_client.py` | Veo API 래퍼 (텍스트/이미지 기반 생성) |
| `utils/video_tools.py` | 프레임 추출, 클립 병합 유틸리티 |
| `templates/index.html` | 클립 생성 현황 및 진행률 UI |

**동작 흐름**:
```
마스터 프롬프트 + 클립 수 입력
    → POST /extend
    → 클립 1: 텍스트 기반 Veo 생성
    → 클립 N: 이전 클립의 마지막 프레임 추출 → 이미지 기반 생성
    → FFmpeg로 모든 클립 병합
    → 최종 영상 다운로드 제공
```

**유틸리티 함수 직접 사용**:
```python
from utils import generate_video_from_text, extract_last_frame, merge_videos_ffmpeg

# 텍스트 기반 비디오 생성
generate_video_from_text(client, "A forest at dawn", "clip_1.mp4")

# 마지막 프레임 추출
extract_last_frame("clip_1.mp4", "last_frame.jpg")

# 클립 병합
merge_videos_ffmpeg(["clip_1.mp4", "clip_2.mp4"], "merged.mp4")
```

---

### 5.4 `video_style_app` — 비디오 스타일 전이 (Video-to-Video)

**기능**: 업로드된 비디오의 프레임을 AI로 스타일 변환하여 새로운 화풍의 비디오를 생성합니다.

```bash
cd video_style_app

# 환경 설정
cp .env.example .env
# .env에 API 키 입력

# 패키지 설치
pip install -r requirements.txt

# 서버 실행
python main.py

# 브라우저 접속
# http://127.0.0.1:8000
```

**주요 파일**:
| 파일 | 설명 |
|------|------|
| `main.py` | FastAPI 서버, 스타일 전이 파이프라인 |
| `utils/frame_extractor.py` | 비디오 프레임 추출 (샘플링 지원) |
| `utils/style_transfer.py` | Gemini 이미지 생성 API 기반 스타일 적용 |
| `utils/video_builder.py` | 프레임 → 비디오 재조합 |
| `templates/index.html` | 다크 테마 UI, 스타일 선택 카드 |

**지원 스타일 프리셋**:
| 키 | 스타일 이름 | 설명 |
|----|------------|------|
| `ghibli` | 스튜디오 지브리 | 수채화 텍스처, 따뜻한 색감, 손그림 느낌 |
| `vangogh` | 반 고흐 유화 | 굵은 붓터치, 소용돌이 패턴, 후기 인상주의 |
| `cyberpunk` | 사이버펑크 | 네온 불빛, 어두운 분위기, 미래 도시 |
| `noir` | 흑백 필름 누아르 | 강한 명암 대비, 1940년대 시네마 스타일 |
| `watercolor` | 수채화 | 부드러운 색 번짐, 종이 질감 |
| `anime` | 일본 애니메이션 | 셀 쉐이딩, 선명한 색상, 선명한 윤곽선 |

**동작 흐름**:
```
비디오 업로드 + 스타일 선택
    → POST /transfer
    → 프레임 추출 (sample_rate에 따라 샘플링)
    → 각 프레임에 Gemini 이미지 생성 API로 스타일 적용
    → OpenCV로 프레임 → 비디오 재조합
    → 결과 비디오 다운로드 제공
```

**나만의 스타일 추가하기**:
`utils/style_transfer.py`의 `STYLE_PRESETS` 딕셔너리에 새 스타일을 추가합니다:
```python
STYLE_PRESETS["my_style"] = (
    "My custom style description. "
    "Maintain the same composition and subjects."
)
```

---

## ⚠️ 공통 주의 사항

1. **API 비용**: Veo 및 Imagen API는 사용량에 따라 비용이 발생합니다. [Google AI Studio 요금 정책](https://ai.google.dev/pricing) 확인 필수.

2. **생성 시간**: Veo 비디오 생성은 1~5분, 스타일 전이는 프레임 수에 따라 더 오래 걸릴 수 있습니다.

3. **모델 접근 권한**: `veo-3.1-generate-preview` 모델은 미리보기 단계로 특정 계정에만 접근이 허용될 수 있습니다.

4. **reload 모드 주의**: `uvicorn --reload` 옵션은 BackgroundTasks와 충돌할 수 있습니다. 개발 중 코드 변경 후 서버를 직접 재시작하세요.

5. **API 속도 제한**: 스타일 전이 시 프레임당 API를 호출하므로 속도 제한(Rate Limit)에 걸릴 수 있습니다. `api_delay` 파라미터로 조절하세요.

---

## 🛠️ 문제 해결 (FAQ)

| 증상 | 원인 | 해결 방법 |
|------|------|-----------|
| `GEMINI_API_KEY` 오류 | .env 파일 미설정 | `.env.example` → `.env` 복사 후 키 입력 |
| 비디오 생성이 TIMEOUT | 네트워크 지연 또는 서버 부하 | `OPERATION_TIMEOUT` 값 증가 (기본 600초) |
| FFmpeg 명령 오류 | FFmpeg 미설치 | 위 설치 가이드 참고, 또는 OpenCV 대체 함수 사용 |
| 이미지 업로드 오류 | 파일 크기 초과 | FastAPI 기본 업로드 크기 제한 확인 |
| 스타일 변환 실패 | API 속도 제한 | `api_delay` 값을 1.0~2.0으로 증가 |

---

## 📚 참고 자료

- [Google AI Studio](https://aistudio.google.com)
- [Gemini API 문서](https://ai.google.dev/docs)
- [Veo API 가이드](https://ai.google.dev/api/video)
- [FastAPI 공식 문서](https://fastapi.tiangolo.com)
- [교재 참고 동영상](https://youtu.be/6S5uzZOG7wU)
