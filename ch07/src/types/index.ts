// =====================================================
// NewsFlow - TypeScript 타입 정의
// =====================================================

/**
 * 로딩 상태를 나타내는 열거형(enum)
 *
 * IDLE    : 초기 대기 상태 (검색 전)
 * LOADING : API 요청 중 (스피너 표시)
 * SUCCESS : 모든 작업 완료 (요약 + 카카오 전송 성공)
 * ERROR   : 오류 발생 (에러 메시지 표시)
 */
export enum LoadingState {
  IDLE    = 'idle',
  LOADING = 'loading',
  SUCCESS = 'success',
  ERROR   = 'error',
}

/**
 * 뉴스 요약 결과 타입
 *
 * keyword : 사용자가 입력한 검색 키워드
 * summary : Gemini AI가 생성한 요약 내용
 */
export interface NewsSummaryResult {
  keyword: string;
  summary: string;
}

/**
 * 에러 상태 타입
 *
 * hasError : 에러 발생 여부 (true/false)
 * message  : 사용자에게 표시할 에러 메시지
 */
export interface ErrorState {
  hasError: boolean;
  message:  string;
}
