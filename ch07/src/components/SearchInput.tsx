// =====================================================
// NewsFlow - 검색 입력 컴포넌트
// =====================================================
// 사용자가 뉴스 검색 키워드를 입력하고
// 검색 버튼을 클릭하면 요약이 시작됩니다.
// 로딩 중에는 버튼이 비활성화되어 중복 요청을 방지합니다.
// =====================================================

import React, { useState, KeyboardEvent } from 'react';
import { Search, Loader2 } from 'lucide-react';
import { LoadingState } from '../types';

interface Props {
  /** 검색 실행 시 호출되는 콜백 함수 */
  onSearch: (keyword: string) => void;
  /** 현재 로딩 상태 */
  loadingState: LoadingState;
}

export const SearchInput: React.FC<Props> = ({ onSearch, loadingState }) => {
  const [keyword, setKeyword] = useState<string>('');
  const isLoading = loadingState === LoadingState.LOADING;

  /** 검색 실행 */
  const handleSubmit = () => {
    const trimmed = keyword.trim();
    if (trimmed && !isLoading) {
      onSearch(trimmed);
    }
  };

  /** Enter 키 입력 처리 */
  const handleKeyDown = (e: KeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'Enter') {
      handleSubmit();
    }
  };

  return (
    <div className="flex flex-col items-center w-full space-y-3 px-4">
      <div className="flex w-full max-w-2xl gap-2">
        {/* 검색 입력창 */}
        <div className="relative flex-1">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
          <input
            type="text"
            value={keyword}
            onChange={(e) => setKeyword(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="검색할 키워드를 입력하세요 (예: AI, 반도체, 경제)"
            disabled={isLoading}
            className="
              w-full pl-10 pr-4 py-3
              border border-gray-300 rounded-xl
              bg-white shadow-sm
              text-gray-800 placeholder-gray-400
              focus:outline-none focus:ring-2 focus:ring-blue-400 focus:border-transparent
              disabled:bg-gray-100 disabled:cursor-not-allowed
              transition
            "
          />
        </div>

        {/* 검색 버튼 */}
        <button
          onClick={handleSubmit}
          disabled={isLoading || !keyword.trim()}
          className="
            flex items-center gap-2
            px-6 py-3
            bg-blue-600 hover:bg-blue-700 active:bg-blue-800
            text-white font-semibold rounded-xl shadow
            disabled:bg-gray-300 disabled:cursor-not-allowed
            transition
          "
        >
          {isLoading ? (
            <>
              <Loader2 className="w-5 h-5 animate-spin" />
              <span>분석 중...</span>
            </>
          ) : (
            <>
              <Search className="w-5 h-5" />
              <span>검색</span>
            </>
          )}
        </button>
      </div>

      {/* 로딩 안내 메시지 */}
      {isLoading && (
        <p className="text-sm text-blue-500 animate-pulse">
          Gemini AI가 뉴스를 분석하고 카카오톡으로 전송하는 중입니다...
        </p>
      )}
    </div>
  );
};
