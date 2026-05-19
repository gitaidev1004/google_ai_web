// =====================================================
// NewsFlow - 헤더 컴포넌트
// =====================================================
// 애플리케이션 상단에 표시되는 제목 영역입니다.
// 서비스 이름과 간단한 설명을 표시합니다.
// =====================================================

import React from 'react';
import { Newspaper } from 'lucide-react';

export const Header: React.FC = () => {
  return (
    <header className="w-full py-10 flex flex-col items-center justify-center space-y-3">
      {/* 로고 아이콘 + 서비스명 */}
      <div className="flex items-center space-x-3">
        <div className="bg-blue-600 text-white p-2 rounded-xl shadow">
          <Newspaper className="w-7 h-7" />
        </div>
        <h1 className="text-3xl font-extrabold text-gray-800 tracking-tight">
          News<span className="text-blue-600">Flow</span>
        </h1>
      </div>

      {/* 서비스 설명 */}
      <p className="text-sm text-gray-500 text-center max-w-md">
        Google Gemini AI가 최신 뉴스를 분석하고 요약합니다.
        <br />
        요약 결과는 카카오톡으로 실시간 전송됩니다.
      </p>
    </header>
  );
};
