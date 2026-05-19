import google.generativeai as genai


def get_health_advice(nutrition_result: dict,
                      user_profile: dict = None) -> str:
    """
    영양 분석 결과를 바탕으로 건강 조언을 생성합니다.

    Args:
        nutrition_result: analyze_food()의 반환값
        user_profile: 사용자 프로필 (나이, 성별, 목표 등)

    Returns:
        한국어로 작성된 건강 조언 문자열
    """
    model = genai.GenerativeModel("gemini-1.5-flash")

    profile_str = ""
    if user_profile:
        profile_str = f"""
사용자 정보:
- 나이: {user_profile.get("age", "미입력")}세
- 성별: {user_profile.get("gender", "미입력")}
- 목표: {user_profile.get("goal", "건강 유지")}
- 건강 조건: {user_profile.get("conditions", "없음")}
"""

    foods_str = "\n".join([
        f"- {f['name_ko']}: {f['calories_kcal']}kcal "
        f"(탄수화물 {f['nutrition']['carbohydrate_g']}g, "
        f"단백질 {f['nutrition']['protein_g']}g, "
        f"지방 {f['nutrition']['fat_g']}g)"
        for f in nutrition_result["foods"]
    ])

    prompt = f"""
당신은 친절한 영양사입니다. 아래 식사 정보를 바탕으로
구체적이고 실용적인 건강 조언을 한국어로 3~5문장으로 작성하세요.

섭취 음식:
{foods_str}

총 칼로리: {nutrition_result["total_calories"]}kcal
건강 점수: {nutrition_result["health_score"]}/10

{profile_str}

조언 내용에 포함할 사항:
1. 이 식사의 장점과 주의할 점
2. 부족한 영양소 보충 방법
3. 다음 끼니 추천 방향
"""

    response = model.generate_content(prompt)
    return response.text
