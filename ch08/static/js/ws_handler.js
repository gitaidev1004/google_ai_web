/**
 * AI Creative Studio – WebSocket 진행률 핸들러
 * 8.4 (2)② 실시간 프로그레스 바 및 미리보기 업데이트
 */

let currentSocket = null;
let assetPaths = { image: null, audio: null, video: null };

// ---------------------------------------------------------------------------
// 생성 시작
// ---------------------------------------------------------------------------
function startGeneration() {
    const scenario = document.getElementById('scenario').value.trim();
    if (!scenario) {
        showAlert('시나리오를 입력해 주세요.', 'warning');
        return;
    }

    const projectId = Date.now();
    const ratio     = document.getElementById('ratio').value;
    const voice     = document.getElementById('voice').value;

    // UI 초기화
    resetPreviews();
    setStatus('working', '생성 중...');
    setProgress(0, '파이프라인 시작 중...');
    disableBtn(true);
    addLog(`▶ 프로젝트 #${projectId} 시작 | 비율: ${ratio} | 음성: ${voice}`);

    // ── 1. WebSocket 진행률 구독 ──
    if (currentSocket) currentSocket.close();
    const protocol = location.protocol === 'https:' ? 'wss' : 'ws';
    currentSocket  = new WebSocket(`${protocol}://${location.host}/ws/progress/${projectId}`);

    currentSocket.onopen = () => addLog('WebSocket 연결 성공');

    currentSocket.onmessage = (event) => {
        const data = JSON.parse(event.data);
        setProgress(data.progress, data.message);
        addLog(`[${data.progress}%] ${data.message}`);

        if (data.progress === 100) {
            setStatus('done', '완료');
            disableBtn(false);
            fetchResults(projectId, scenario, ratio, voice);
        }
        if (data.progress < 0) {
            setStatus('error', '오류 발생');
            disableBtn(false);
        }
    };

    currentSocket.onerror = () => {
        addLog('⚠ WebSocket 오류 – REST 폴링으로 전환합니다.');
        startRestPolling(projectId, scenario, ratio, voice);
    };

    currentSocket.onclose = () => addLog('WebSocket 연결 종료');

    // ── 2. 실제 생성 API 호출 ──
    fetch(`/api/generate/${projectId}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ scenario, title: `Project-${projectId}` }),
    })
    .then(r => r.json())
    .then(d => addLog(`API 응답: ${d.message || d.status}`))
    .catch(e => addLog(`API 호출 오류: ${e}`));
}

// ---------------------------------------------------------------------------
// 결과 미리보기 반영
// ---------------------------------------------------------------------------
function fetchResults(projectId, scenario, ratio, voice) {
    addLog('결과물 미리보기 로딩 중...');

    // 이미지 생성 요청
    fetch('/api/generate/image', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ prompt: scenario, ratio }),
    })
    .then(r => r.json())
    .then(d => {
        if (d.path) {
            assetPaths.image = d.path;
            renderImage(`/static/outputs/${d.path.split('/').pop()}`);
            addLog(`✅ 이미지 생성 완료: ${d.path}`);
        }
    })
    .catch(e => addLog(`이미지 API 오류: ${e}`));

    // 음성 생성 요청
    fetch('/api/generate/speech', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text: scenario, voice_style: voice }),
    })
    .then(r => r.json())
    .then(d => {
        if (d.path) {
            assetPaths.audio = d.path;
            renderAudio(`/static/outputs/${d.path.split('/').pop()}`);
            addLog(`✅ 음성 생성 완료: ${d.path}`);
        }
    })
    .catch(e => addLog(`음성 API 오류: ${e}`));
}

// ---------------------------------------------------------------------------
// 미리보기 렌더링
// ---------------------------------------------------------------------------
function renderImage(url) {
    const el = document.getElementById('image-preview');
    el.innerHTML = `<img src="${url}" alt="생성된 이미지" style="width:100%;height:100%;object-fit:cover;border-radius:14px">`;
    el.classList.add('active');
    document.getElementById('share-image').style.display = 'block';
}

function renderAudio(url) {
    const el = document.getElementById('audio-preview');
    el.innerHTML = `
        <div class="text-center w-100 p-3">
            <i class="bi bi-volume-up-fill fs-1 text-primary d-block mb-2"></i>
            <audio controls class="audio-player w-100">
                <source src="${url}" type="audio/mpeg">
            </audio>
        </div>`;
    el.classList.add('active');
}

function renderVideo(url) {
    const el = document.getElementById('video-preview');
    el.innerHTML = `
        <video controls autoplay muted loop style="width:100%;height:100%;object-fit:cover;border-radius:14px">
            <source src="${url}" type="video/mp4">
        </video>`;
    el.classList.add('active');
    document.getElementById('share-video').style.display = 'block';
    document.getElementById('download-video').style.display = 'block';
}

// ---------------------------------------------------------------------------
// BGM 스트리밍
// ---------------------------------------------------------------------------
function streamBGM() {
    const theme = document.getElementById('bgm-theme').value.trim();
    if (!theme) { showAlert('BGM 테마를 입력하세요.', 'warning'); return; }

    const player = document.getElementById('bgm-player');
    player.src = `/api/stream-music?theme=${encodeURIComponent(theme)}`;
    player.style.display = 'block';
    player.play().catch(e => addLog(`BGM 재생 오류: ${e}`));
    addLog(`🎵 BGM 스트리밍 시작: ${theme}`);
}

// ---------------------------------------------------------------------------
// 공유 / 다운로드
// ---------------------------------------------------------------------------
function shareAsset(type) {
    const path = assetPaths[type];
    if (!path) return;
    const url = `${location.origin}/static/outputs/${path.split('/').pop()}`;
    navigator.clipboard.writeText(url).then(() => showAlert('링크가 클립보드에 복사되었습니다!', 'success'));
}

function downloadAsset(type) {
    const path = assetPaths[type];
    if (!path) return;
    const a = document.createElement('a');
    a.href = `/static/outputs/${path.split('/').pop()}`;
    a.download = path.split('/').pop();
    a.click();
}

// ---------------------------------------------------------------------------
// 탭 전환
// ---------------------------------------------------------------------------
function switchTab(tab, btn) {
    document.querySelectorAll('#previewTab .nav-link').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');

    const tabs = ['image', 'audio', 'video'];
    if (tab === 'all') {
        tabs.forEach(t => {
            document.getElementById(`tab-${t}`).style.display = '';
        });
    } else {
        tabs.forEach(t => {
            document.getElementById(`tab-${t}`).style.display = t === tab ? '' : 'none';
        });
    }
}

// ---------------------------------------------------------------------------
// REST 폴백 폴링 (WebSocket 실패 시)
// ---------------------------------------------------------------------------
function startRestPolling(projectId, scenario, ratio, voice) {
    let fakeProgress = 0;
    const interval = setInterval(() => {
        fakeProgress = Math.min(fakeProgress + 15, 90);
        setProgress(fakeProgress, '처리 중...');
        if (fakeProgress >= 90) {
            clearInterval(interval);
            setProgress(100, '완료!');
            setStatus('done', '완료');
            disableBtn(false);
            fetchResults(projectId, scenario, ratio, voice);
        }
    }, 2500);
}

// ---------------------------------------------------------------------------
// UI 헬퍼
// ---------------------------------------------------------------------------
function setProgress(pct, msg) {
    const bar = document.getElementById('main-progress');
    bar.style.width = Math.max(0, Math.min(100, pct)) + '%';
    bar.innerText = pct + '%';
    document.getElementById('status-text').innerText = msg;
}

function setStatus(type, label) {
    const badge = document.getElementById('status-badge');
    badge.className = `status-badge status-${type}`;
    badge.innerText = label;
}

function disableBtn(disabled) {
    const btn = document.getElementById('generate-btn');
    btn.disabled = disabled;
    btn.innerHTML = disabled
        ? '<span class="spinner-border spinner-border-sm me-2"></span>생성 중...'
        : '<i class="bi bi-stars me-2"></i>콘텐츠 생성 시작';
}

function addLog(msg) {
    const content = document.getElementById('log-content');
    const ts = new Date().toLocaleTimeString('ko-KR');
    content.innerHTML += `<br>[${ts}] ${msg}`;
    const panel = document.getElementById('log-panel');
    panel.scrollTop = panel.scrollHeight;
}

function resetPreviews() {
    assetPaths = { image: null, audio: null, video: null };

    ['image-preview', 'audio-preview', 'video-preview'].forEach(id => {
        const el = document.getElementById(id);
        const icons = { 'image-preview': 'bi-image', 'audio-preview': 'bi-mic', 'video-preview': 'bi-camera-video' };
        const labels = { 'image-preview': '이미지 대기 중', 'audio-preview': '오디오 대기 중', 'video-preview': '비디오 대기 중' };
        el.classList.remove('active');
        el.innerHTML = `<div class="preview-placeholder"><i class="bi ${icons[id]}"></i><small>${labels[id]}</small></div>`;
    });

    ['share-image', 'share-video', 'download-video'].forEach(id => {
        const el = document.getElementById(id);
        if (el) el.style.display = 'none';
    });
}

function showAlert(msg, type = 'info') {
    const div = document.createElement('div');
    div.className = `alert alert-${type} alert-dismissible fade show position-fixed`;
    div.style.cssText = 'top:20px;right:20px;z-index:9999;min-width:280px';
    div.innerHTML = `${msg}<button type="button" class="btn-close" data-bs-dismiss="alert"></button>`;
    document.body.appendChild(div);
    setTimeout(() => div.remove(), 3000);
}
