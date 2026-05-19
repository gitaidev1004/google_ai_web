import os
from google import genai
from dotenv import load_dotenv

load_dotenv()


def analyze_code_quality(file_path: str) -> str:
    """
    주어진 파이썬 파일을 분석하여 버그, 스타일, 성능 개선점을 보고서 형식으로 반환합니다.

    Args:
        file_path: 분석할 파이썬 소스 파일 경로

    Returns:
        분석 보고서 문자열
    """
    client = genai.Client(api_key=os.environ["GOOGLE_API_KEY"])

    with open(file_path, "r", encoding="utf-8") as f:
        source_code = f.read()

    prompt = f"""
아래 파이썬 코드를 분석하여 다음 항목을 보고서 형식으로 작성해줘:
1. 잠재적인 버그 또는 런타임 에러 가능성
2. PEP 8 스타일 가이드 준수 여부
3. 성능 최적화 제안

코드 내용:
```python
{source_code}
```
"""
    response = client.models.generate_content(
        model="gemini-2.0-flash",
        contents=prompt,
    )
    return response.text


# 실행 예시
if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("사용법: python code_analyzer.py <분석할_파일.py>")
    else:
        result = analyze_code_quality(sys.argv[1])
        print(result)
