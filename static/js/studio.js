'use strict';

// ── STATE ──
let analyticsWS = null;
let chatWS = null;
let isLive = IS_LIVE;
let currentStreamId = STREAM_ID;
let timerInterval = null;
let streamStart = null;
let isMuted = false;
let isCamOff = false;

// ── ELEMENTS ──
const chatInput   = document.getElementById('chatInput');
const chatSend    = document.getElementById('chatSend');
const chatMsgs    = document.getElementById('chatMessages');
const typingInd   = document.getElementById('typingInd');
const goLiveBtn   = document.getElementById('goLiveBtn');
const endStreamBtn= document.getElementById('endStreamBtn');
const liveOverlay = document.getElementById('liveOverlay');
const liveTimer   = document.getElementById('liveTimer');
const viewerBadge = document.getElementById('viewerBadge');

// ── INIT ──
if (isLive && currentStreamId) {
  startStudio();
}

function startStudio() {
  connectChatWS(currentStreamId);
  connectAnalyticsWS(currentStreamId);
  startLiveUI();
}

// ── LIVE UI ──
function startLiveUI() {
  goLiveBtn.style.display  = 'none';
  endStreamBtn.style.display = '';
  liveOverlay.style.display  = 'flex';
  chatInput.disabled = false;

  // Animate preview canvas
  const canvas = document.getElementById('previewCanvas');
  const offline = document.getElementById('previewOffline');
  if (canvas && offline) {
    offline.style.display = 'none';
    canvas.style.display  = 'block';
    drawPreviewAnimation(canvas);
  }

  // Timer
  streamStart = Date.now();
  timerInterval = setInterval(() => {
    const elapsed = Math.floor((Date.now() - streamStart) / 1000);
    const h = String(Math.floor(elapsed / 3600)).padStart(2,'0');
    const m = String(Math.floor((elapsed % 3600) / 60)).padStart(2,'0');
    const s = String(elapsed % 60).padStart(2,'0');
    liveTimer.textContent = `${h}:${m}:${s}`;
  }, 1000);
}

function stopLiveUI() {
  goLiveBtn.style.display  = '';
  endStreamBtn.style.display = 'none';
  liveOverlay.style.display  = 'none';
  chatInput.disabled = true;
  clearInterval(timerInterval);
  const canvas = document.getElementById('previewCanvas');
  const offline = document.getElementById('previewOffline');
  if (canvas && offline) { canvas.style.display='none'; offline.style.display=''; }
}

// ── ANIMATED PREVIEW (waveform placeholder) ──
function drawPreviewAnimation(canvas) {
  const ctx = canvas.getContext('2d');
  let frame = 0;
  function draw() {
    if (!isLive) return;
    canvas.width  = canvas.offsetWidth  || 800;
    canvas.height = canvas.offsetHeight || 450;
    const w = canvas.width, h = canvas.height;
    ctx.clearRect(0, 0, w, h);
    // Background gradient
    const grad = ctx.createRadialGradient(w/2, h/2, 0, w/2, h/2, w/2);
    grad.addColorStop(0, '#1a0a2e');
    grad.addColorStop(1, '#0e0e10');
    ctx.fillStyle = grad;
    ctx.fillRect(0, 0, w, h);
    // Waveform
    ctx.beginPath();
    ctx.strokeStyle = 'rgba(145,70,255,0.5)';
    ctx.lineWidth = 2;
    for (let x = 0; x < w; x++) {
      const y = h/2 + Math.sin((x * 0.02) + frame * 0.05) * 40 * Math.sin(frame * 0.02)
              + Math.sin((x * 0.04) + frame * 0.03) * 20;
      x === 0 ? ctx.moveTo(x, y) : ctx.lineTo(x, y);
    }
    ctx.stroke();
    // Particles
    for (let i = 0; i < 3; i++) {
      const px = (w * 0.3 * i + frame * (i+1) * 0.4) % w;
      const py = h/2 + Math.sin(frame * 0.04 + i) * 80;
      ctx.beginPath();
      ctx.arc(px, py, 2, 0, Math.PI * 2);
      ctx.fillStyle = `rgba(145,70,255,${0.3 + 0.2 * Math.sin(frame * 0.1 + i)})`;
      ctx.fill();
    }
    // Scanlines
    ctx.fillStyle = 'rgba(0,0,0,0.03)';
    for (let y = 0; y < h; y += 3) { ctx.fillRect(0, y, w, 1); }
    // LIVE indicator
    ctx.font = 'bold 12px Share Tech Mono, monospace';
    ctx.fillStyle = '#eb0400';
    ctx.fillText('● LIVE', 14, h - 14);
    frame++;
    requestAnimationFrame(draw);
  }
  draw();
}

// ── GO LIVE ──
function handleGoLive() {
  openModal('goLiveModal');
}

async function confirmGoLive() {
  const title    = document.getElementById('liveTitle').value.trim() || 'My Stream';
  const category = document.getElementById('liveCategory').value;
  const tags     = document.getElementById('liveTags').value;

  try {
    const res = await fetch('/streams/go-live/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'X-CSRFToken': CSRF_TOKEN },
      body: JSON.stringify({ title, category, tags }),
    });
    const data = await res.json();
    if (data.id) {
      currentStreamId = data.id;
      isLive = true;
      closeModal('goLiveModal');
      document.getElementById('streamTitle').textContent = title;
      appendSystemMsg('🔴 You are now LIVE!');
      startStudio();
    }
  } catch(e) { console.error('Go live error', e); }
}

// ── END STREAM ──
async function handleEndStream() {
  if (!currentStreamId) return;
  if (!confirm('End your stream?')) return;
  try {
    const res = await fetch(`/streams/${currentStreamId}/end/`, {
      method: 'POST',
      headers: { 'X-CSRFToken': CSRF_TOKEN },
    });
    const data = await res.json();
    if (data.success) {
      isLive = false;
      analyticsWS?.close();
      chatWS?.close();
      stopLiveUI();
      appendSystemMsg(`Stream ended — Duration: ${data.duration}`);
      resetMetrics();
    }
  } catch(e) { console.error('End stream error', e); }
}

// ── ANALYTICS WEBSOCKET ──
function connectAnalyticsWS(streamId) {
  if (!streamId) return;
  const proto = location.protocol === 'https:' ? 'wss' : 'ws';
  analyticsWS = new WebSocket(`${proto}://${location.host}/ws/analytics/${streamId}/`);

  analyticsWS.onmessage = (e) => {
    const d = JSON.parse(e.data);
    if (d.type !== 'metric') return;
    // Update metric cells
    setMetric('mViewers', d.viewers, '');
    setMetric('mChat', d.chat_rpm, '/min');
    setMetric('mBitrate', d.bitrate, ' kbps');
    setMetric('mFps', d.fps, '');
    setMetric('mCpu', d.cpu, '%');
    document.getElementById('mFollows').textContent = '+' + d.new_followers;
    viewerBadge.textContent = d.viewers + ' viewers';
    // CPU colour
    const cpuEl = document.getElementById('mCpu');
    cpuEl.className = 'metric-cell-val ' + (d.cpu > 80 ? 'bad' : d.cpu > 60 ? 'warn' : '');
  };
}

function setMetric(id, val, suffix) {
  const el = document.getElementById(id);
  if (el) el.textContent = val + suffix;
}

function resetMetrics() {
  ['mViewers','mChat','mBitrate','mFps','mCpu','mFollows'].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.textContent = '—';
  });
}

// ── CHAT WEBSOCKET ──
function connectChatWS(streamId) {
  if (!streamId) return;
  const proto = location.protocol === 'https:' ? 'wss' : 'ws';
  chatWS = new WebSocket(`${proto}://${location.host}/ws/chat/${streamId}/`);

  chatWS.onmessage = (e) => {
    const data = JSON.parse(e.data);
    if (data.type === 'chat_message') {
      appendChatMsg(data);
    } else if (data.type === 'viewer_event') {
      appendSystemMsg(`${data.user} ${data.event === 'join' ? 'joined' : 'left'} the chat`);
    } else if (data.type === 'typing_indicator') {
      typingInd.textContent = data.is_typing ? `${data.display_name} is typing…` : '';
    }
  };
  chatWS.onclose = () => {
    if (isLive) setTimeout(() => connectChatWS(streamId), 2000);
  };
}

// ── SEND CHAT ──
function sendChat() {
  const text = chatInput.value.trim();
  if (!text || !chatWS || chatWS.readyState !== WebSocket.OPEN) return;
  chatWS.send(JSON.stringify({ type: 'chat', content: text }));
  chatInput.value = '';
}

chatSend?.addEventListener('click', sendChat);
chatInput?.addEventListener('keydown', e => { if (e.key === 'Enter') sendChat(); });

// ── RENDER CHAT ──
function appendChatMsg(m) {
  const welcome = chatMsgs.querySelector('.chat-system');
  if (welcome?.textContent.includes('will appear')) welcome.remove();

  const div = document.createElement('div');
  div.className = 'chat-msg';
  div.innerHTML = `
    <div class="chat-avatar" style="background:${m.author_color}">${m.author_initials}</div>
    <div class="chat-body">
      <span class="chat-author${m.is_partner?' partner':''}" style="color:${m.author_color}">${esc(m.author_name || m.author)}</span>
      <span class="chat-text">${esc(m.content)}</span>
      <span class="chat-time">${m.timestamp}</span>
    </div>`;
  chatMsgs.appendChild(div);
  chatMsgs.scrollTop = chatMsgs.scrollHeight;
}

function appendSystemMsg(text) {
  const div = document.createElement('div');
  div.className = 'chat-system';
  div.textContent = text;
  chatMsgs.appendChild(div);
  chatMsgs.scrollTop = chatMsgs.scrollHeight;
}

// ── MIC / CAM CONTROLS ──
function toggleMute() {
  isMuted = !isMuted;
  const btn = document.getElementById('muteBtn');
  if (btn) {
    btn.style.color = isMuted ? 'var(--live)' : '';
    btn.style.borderColor = isMuted ? 'var(--live)' : '';
  }
}
function toggleCam() {
  isCamOff = !isCamOff;
  const btn = document.getElementById('camBtn');
  if (btn) {
    btn.style.color = isCamOff ? 'var(--live)' : '';
    btn.style.borderColor = isCamOff ? 'var(--live)' : '';
  }
}

// ── SETTINGS ──
function saveSettings() {
  closeModal('streamSettingsModal');
}
function copyStreamKey() {
  const inp = document.getElementById('streamKeyInput');
  inp.type = 'text';
  inp.select();
  document.execCommand('copy');
  inp.type = 'password';
}

// ── ESCAPE ──
function esc(s) { return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;'); }
