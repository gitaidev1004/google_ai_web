// =====================================================
// NewsFlow - 메인 앱 컴포넌트
// =====================================================
// 애플리케이션의 최상위 컴포넌트입니다.
// 상태 관리와 전체 레이아웃을 담당하며,
// Gemini AI 요약 → Flask 서버 → 카카오 전송의
// 전체 흐름을 조율합니다.
// =====================================================

import React, { useState } from 'react';
import { Header }      from './components/Header';
import { SearchInput } from './components/SearchInput';
import { SummaryCard } from './components/SummaryCard';
import { searchAndSummarizeNews } from './services/geminiService';
import { LoadingState, NewsSummaryResult, ErrorState } from './types';
import { AlertCircle } from 'lucide-react';

// Flask 백엔드 서버 주소
// 카카오 서버(python kakao_server.py)가 실행 중이어야 합니다.
const KAKAO_SERVER_URL = 'http://127.0.0.1:8000/send-summary';

const App: React.FC = () => {
  // ── 상태 관리 ──────────────────────────────────────
  const [loadingState, setLoadingState] = useState<LoadingState>(LoadingState.IDLE);
  const [result,       setResult]       = useState<NewsSummaryResult | null>(null);
  const [error,        setError]        = useState<ErrorState>({ hasError: false, message: '' });

  // ── 검색 핸들러 ────────────────────────────────────
  /**
   * 사용자가 검색 버튼을 클릭하거나 Enter를 누를 때 실행됩니다.
   *
   * 처리 흐름:
   * 1. Gemini AI로 뉴스 요약 생성
   * 2. 화면에 요약 결과 표시
   * 3. Flask 서버로 요약 전송 → 카카오톡 메시지 발송
   *
   * @param keyword - 사용자가 입력한 검색 키워드
   */
  const handleSearch = async (keyword: string) => {
    // 초기화
    setLoadingState(LoadingState.LOADING);
    setError({ hasError: false, message: '' });
    setResult(null);

    try {
      // ── STEP 1: Gemini AI로 뉴스 요약 생성 ──────────
      const summaryText: string = await searchAndSummarizeNews(keyword);

      // ── STEP 2: 화면 상태 업데이트 ──────────────────
      const newResult: NewsSummaryResult = {
        keyword,
        summary: summaryText,
      };
      setResult(newResult);

      // ── STEP 3: Flask 서버로 요약 전송 (카카오 메시지) ──
      const response = await fetch(KAKAO_SERVER_URL, {
        method:  'POST',
        headers: { 'Content-Type': 'application/json' },
        body:    JSON.stringify({ summary: newResult.summary }),
      });

      // HTTP 오류 처리 (4xx / 5xx)
      if (!response.ok) {
        const errorBody = await response.json().catch(() => ({
          message: `HTTP 에러: ${response.status} ${response.statusText}`,
        }));
        throw new Error(`카카오 서버 전송 실패: ${errorBody.message || '알 수 없는 서버 오류'}`);
      }

      // ── STEP 4: 모든 작업 성공 ──────────────────────
      setLoadingState(LoadingState.SUCCESS);

    } catch (err: unknown) {
      // ── 오류 처리 ────────────────────────────────────
      const message = err instanceof Error
        ? err.message
        : '알 수 없는 오류가 발생했습니다. 잠시 후 다시 시도해주세요.';

      console.error('[NewsFlow] 오류 발생:', err);
      setError({ hasError: true, message });
      setLoadingState(LoadingState.ERROR);
    }
  };

  // ── 렌더링 ─────────────────────────────────────────
  return (
    <div className="min-h-screen bg-gray-50 font-sans pb-20">
      <div className="container mx-auto">

        {/* 헤더 */}
        <Header />

        {/* 메인 콘텐츠 */}
        <main className="flex flex-col items-center justify-center space-y-8">

          {/* 검색 입력창 */}
          <div className="w-full">
            <SearchInput onSearch={handleSearch} loadingState={loadingState} />
          </div>

          {/* 에러 메시지 */}
          {loadingState === LoadingState.ERROR && error.hasError && (
            <div className="w-full max-w-2xl px-4 animate-in fade-in slide-in-from-bottom-4">
              <div className="bg-red-50 border-l-4 border-red-500 p-4 rounded-r-lg shadow-sm flex items-start space-x-3">
                <AlertCircle className="w-6 h-6 text-red-500 flex-shrink-0 mt-0.5" />
                <div>
                  <h3 className="font-bold text-red-800">오류 발생</h3>
                  <p className="text-red-700 mt-1 text-sm">{error.message}</p>
                </div>
              </div>
            </div>
          )}

          {/* 요약 결과 카드 */}
          {loadingState === LoadingState.SUCCESS && result && (
            <SummaryCard result={result} />
          )}

          {/* 초기 대기 안내 */}
          {loadingState === LoadingState.IDLE && (
            <div className="text-center text-gray-400 mt-12 px-4 space-y-2">
              <p className="text-base">최신 뉴스 트렌드를 빠르고 정확하게 파악하세요.</p>
              <p className="text-sm">
                키워드를 입력하면 Gemini AI가 분석하고 카카오톡으로 전송합니다.
              </p>
            </div>
          )}

        </main>
      </div>
    </div>
  );
};

export default App;
