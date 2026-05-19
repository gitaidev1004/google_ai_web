// =====================================================
// NewsFlow - Gemini AI 서비스
// =====================================================
// Google Gemini API를 호출하여 키워드 기반
// 뉴스 요약을 생성하는 서비스 파일입니다.
// =====================================================

import { GoogleGenerativeAI } from '@google/generative-ai';

// 환경변수에서 API 키 가져오기
// .env 파일의 VITE_GEMINI_API_KEY 값을 사용합니다.
const API_KEY = import.meta.env.VITE_GEMINI_API_KEY as string;

if (!API_KEY) {
  throw new Error(
    '[NewsFlow] VITE_GEMINI_API_KEY 환경변수가 설정되지 않았습니다.\n' +
    '.env 파일을 생성하고 VITE_GEMINI_API_KEY=발급받은_키 를 입력하세요.'
  );
}

// GoogleGenerativeAI 인스턴스 생성
const genAI = new GoogleGenerativeAI(API_KEY);

/**
 * 키워드로 뉴스를 검색하고 Gemini AI로 요약합니다.
 *
 * @param keyword - 검색할 뉴스 키워드 (예: "AI", "반도체", "경제")
 * @returns 요약된 뉴스 내용 (string)
 *
 * @example
 * const summary = await searchAndSummarizeNews("인공지능");
 * console.log(summary);
 */
export async function searchAndSummarizeNews(keyword: string): Promise<string> {
  // gemini-1.5-flash 모델 사용 (빠른 속도 + 무료 티어)
  const model = genAI.getGenerativeModel({ model: 'gemini-1.5-flash' });

  // 뉴스 요약 프롬프트 구성
  const prompt = `
당신은 전문 뉴스 분석가입니다.
'${keyword}'에 관한 최신 뉴스 트렌드를 분석하고,
아래 형식으로 한국어로 답변해 주세요.

[형식]
📰 **'${keyword}' 뉴스 요약**

**핵심 동향:**
• (첫 번째 핵심 내용을 간결하게)
• (두 번째 핵심 내용을 간결하게)
• (세 번째 핵심 내용을 간결하게)

**주요 이슈:**
(2~3문장으로 현재 가장 중요한 이슈를 설명)

**전망:**
(1~2문장으로 향후 전망을 제시)

답변은 명확하고 간결하게, 독자가 빠르게 핵심을 파악할 수 있도록 작성하세요.
  `.trim();

  const result   = await model.generateContent(prompt);
  const response = result.response;
  return response.text();
}
