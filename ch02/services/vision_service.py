from google import genai
from dotenv import load_dotenv
import PIL.Image

load_dotenv()


def describe_image(image_path: str) -> str:
    """
    이미지 파일을 분석하여 상세 설명과 텍스트 추출 결과를 반환합니다.

    Args:
        image_path: 분석할 이미지 파일 경로 (jpg, png 등)

    Returns:
        이미지 분석 결과 문자열
    """
    client = genai.Client()
    img = PIL.Image.open(image_path)
    response = client.models.generate_content(
        model="gemini-2.0-flash",
        contents=["이 이미지에 무엇이 있는지 상세히 설명하고, 텍스트가 있다면 추출해줘.", img],
    )
    return response.text


def analyze_video(video_path: str) -> str:
    """
    비디오 파일을 업로드하고 타임스탬프별 주요 이벤트를 요약합니다.

    Args:
        video_path: 분석할 비디오 파일 경로 (mp4 등)

    Returns:
        비디오 분석 결과 문자열
    """
    client = genai.Client()

    # 비디오 파일 업로드
    video_file = client.files.upload(path=video_path)
    response = client.models.generate_content(
        model="gemini-2.0-flash",
        contents=[video_file, "이 영상의 주요 이벤트를 타임스탬프와 함께 요약해줘."],
    )
    return response.text


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 3:
        print("사용법: python vision_service.py [image|video] <파일경로>")
    else:
        mode, path = sys.argv[1], sys.argv[2]
        if mode == "image":
            print(describe_image(path))
        elif mode == "video":
            print(analyze_video(path))
        else:
            print("모드는 'image' 또는 'video' 중 하나를 선택하세요.")
