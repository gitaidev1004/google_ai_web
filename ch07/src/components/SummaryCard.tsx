// =====================================================
// NewsFlow - 요약 결과 카드 컴포넌트
// =====================================================
// Gemini AI가 반환한 뉴스 요약 내용을
// 카드 형태로 화면에 표시합니다.
// 검색 키워드와 요약 내용이 함께 표시됩니다.
// =====================================================

import React from 'react';
import { CheckCircle, Send } from 'lucide-react';
import { NewsSummaryResult } from '../types';

interface Props {
  /** 뉴스 요약 결과 데이터 */
  result: NewsSummaryResult;
}

export const SummaryCard: React.FC<Props> = ({ result }) => {
  return (
    <div className="w-full max-w-2xl px-4 animate-in fade-in slide-in-from-bottom-4">
      <div className="bg-white border border-gray-200 rounded-2xl shadow-md overflow-hidden">

        {/* 카드 헤더 */}
        <div className="bg-blue-600 px-6 py-4 flex items-center justify-between">
          <div>
            <p className="text-blue-100 text-xs font-medium uppercase tracking-wide">
              AI 뉴스 요약 완료
            </p>
            <h2 className="text-white text-lg font-bold mt-0.5">
              '{result.keyword}' 관련 뉴스
            </h2>
          </div>
          <CheckCircle className="w-8 h-8 text-blue-200" />
        </div>

        {/* 요약 본문 */}
        <div className="px-6 py-5">
          <div className="text-gray-700 text-sm leading-relaxed whitespace-pre-line">
            {result.summary}
          </div>
        </div>

        {/* 카드 푸터 - 카카오 전송 완료 알림 */}
        <div className="px-6 py-3 bg-yellow-50 border-t border-yellow-100 flex items-center gap-2">
          <Send className="w-4 h-4 text-yellow-600 flex-shrink-0" />
          <p className="text-yellow-700 text-xs font-medium">
            위 요약 내용이 카카오톡 '나에게 보내기'로 전송되었습니다.
          </p>
        </div>
      </div>
    </div>
  );
};
