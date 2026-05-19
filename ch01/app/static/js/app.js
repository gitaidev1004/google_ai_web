/**
 * Google AI Studio PBL - 프론트엔드 스크립트
 * FastAPI 백엔드와 통신하여 AI 생성 결과를 화면에 표시합니다.
 */

// ── 공통 유틸리티 ──────────────────────────────────────────────

/**
 * 결과 박스를 표시하는 함수
 * @param {string} elementId - 결과를 표시할 요소 ID
 * @param {string} content   - 표시할 HTML 내용
 * @param {string} type      - 'default' | 'success' | 'error'
 */
function showResult(elementId, content, type = 'default') {
    const el = document.getElementById(elementId);
    el.className = `result-box ${type !== 'default' ? type : ''}`.trim();
    el.innerHTML = content;
    el.classList.remove('hidden');
}

/**
 * 버튼에 로딩 상태를 표시하는 함수
 * @param {HTMLElement} btn  - 버튼 요소
 * @param {boolean}     load - true=로딩중, false=원래대로
 * @param {string}      originalText - 원래 버튼 텍스트
 */
function setLoading(btn, load, originalText) {
    if (load) {
        btn.disabled = true;
        btn.innerHTML = `<span class="spinner"></span> 생성 중...`;
    } else {
        btn.disabled = false;
        btn.innerHTML = originalText;
    }
}

/**
 * API 호출 공통 함수
 * @param {string} url     - API 엔드포인트
 * @param {object} body    - 요청 본문 (JSON)
 * @returns {Promise<object>} 응답 데이터
 */
async function callAPI(url, body) {
    const response = await fetch(url, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body),
    });

    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.detail || `HTTP ${response.status} 오류`);
    }

    return data;
}


// ── 텍스트 생성 ──────────────────────────────────────────────

async function generateText() {
    const prompt = document.getElementById('textPrompt').value.trim();
    const model  = document.getElementById('textModel').value;
    const btn    = event.target;
    const originalText = btn.innerHTML;

    if (!prompt) {
        showResult('textResult', '⚠️ 프롬프트를 입력해주세요.', 'error');
        return;
    }

    setLoading(btn, true, originalText);
    showResult('textResult', '<span class="spinner"></span> Gemini가 텍스트를 생성하고 있습니다...');

    try {
        const data = await callAPI('/api/generate/text', { prompt, model });
        showResult(
            'textResult',
            `<strong>✅ 생성 완료</strong> (모델: ${data.model})<br><br>${escapeHtml(data.result)}`,
            'success'
        );
    } catch (err) {
        showResult('textResult', `❌ 오류 발생: ${err.message}`, 'error');
    } finally {
        setLoading(btn, false, originalText);
    }
}


// ── 이미지 생성 ──────────────────────────────────────────────

async function generateImage() {
    const prompt = document.getElementById('imagePrompt').value.trim();
    const model  = document.getElementById('imageModel').value;
    const btn    = event.target;
    const originalText = btn.innerHTML;

    if (!prompt) {
        showResult('imageResult', '⚠️ 이미지 프롬프트를 입력해주세요.', 'error');
        return;
    }

    setLoading(btn, true, originalText);
    showResult('imageResult', '<span class="spinner"></span> 이미지를 생성하고 있습니다... (최대 30초 소요)');

    try {
        const data = await callAPI('/api/generate/image', { prompt, model });
        showResult(
            'imageResult',
            `<strong>✅ 이미지 생성 완료</strong><br>
            <small>파일: ${data.filename}</small><br>
            <img src="${data.base64}" alt="생성된 이미지" />`,
            'success'
        );
    } catch (err) {
        showResult('imageResult', `❌ 오류 발생: ${err.message}`, 'error');
    } finally {
        setLoading(btn, false, originalText);
    }
}


// ── 모델 목록 불러오기 ────────────────────────────────────────

async function loadModels() {
    const btn = event.target;
    const originalText = btn.innerHTML;
    setLoading(btn, true, originalText);

    try {
        const response = await fetch('/api/models');
        const data = await response.json();

        const categoryColors = {
            gemini: 'badge-blue',
            image:  'badge-green',
            video:  'badge-yellow',
            audio:  'badge-red',
        };
        const categoryLabels = {
            gemini: '텍스트/멀티모달',
            image:  '이미지 생성',
            video:  '비디오 생성',
            audio:  '오디오/음악',
        };

        let html = '<table class="model-table"><thead><tr><th>카테고리</th><th>모델 ID</th><th>모델명</th><th>설명</th></tr></thead><tbody>';

        for (const [category, models] of Object.entries(data)) {
            for (const m of models) {
                html += `<tr>
                    <td><span class="badge ${categoryColors[category]}">${categoryLabels[category]}</span></td>
                    <td><code>${m.id}</code></td>
                    <td>${m.name}</td>
                    <td>${m.desc}</td>
                </tr>`;
            }
        }

        html += '</tbody></table>';
        showResult('modelList', html, 'success');

    } catch (err) {
        showResult('modelList', `❌ 오류 발생: ${err.message}`, 'error');
    } finally {
        setLoading(btn, false, originalText);
    }
}


// ── 서버 상태 확인 ────────────────────────────────────────────

async function checkHealth() {
    const btn = event.target;
    const originalText = btn.innerHTML;
    setLoading(btn, true, originalText);

    try {
        const response = await fetch('/health');
        const data = await response.json();

        const apiStatus = data.api_key_set
            ? '✅ API 키 설정됨'
            : '❌ API 키 미설정 (.env 파일을 확인하세요)';

        showResult(
            'healthResult',
            `<strong>서버 상태:</strong> ${data.status === 'ok' ? '✅ 정상' : '❌ 오류'}<br>
            <strong>API 키:</strong> ${apiStatus}<br>
            <strong>이미지 저장 경로:</strong> ${data.image_dir}`,
            data.api_key_set ? 'success' : 'error'
        );
    } catch (err) {
        showResult('healthResult', `❌ 서버 연결 실패: ${err.message}`, 'error');
    } finally {
        setLoading(btn, false, originalText);
    }
}


// ── 보안 유틸리티 ─────────────────────────────────────────────

/**
 * XSS 방지를 위한 HTML 이스케이프
 */
function escapeHtml(text) {
    const div = document.createElement('div');
    div.appendChild(document.createTextNode(text));
    return div.innerHTML.replace(/\n/g, '<br>');
}


// ── 페이지 로드 시 자동 상태 확인 ──────────────────────────────
window.addEventListener('DOMContentLoaded', () => {
    console.log('🤖 Google AI Studio PBL 앱이 시작되었습니다.');
    console.log('📄 API 문서: http://127.0.0.1:8000/docs');
});
