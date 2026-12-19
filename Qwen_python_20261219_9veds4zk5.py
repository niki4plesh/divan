"""🛋️ Диван — совместный просмотр YouTube с чатом. ВСЁ В ОДНОМ ФАЙЛЕ.
Локально:  pip install fastapi "uvicorn[standard]"
           uvicorn server:app --host 0.0.0.0 --port 8000   ->   http://localhost:8000
Render:    Build Command:  pip install fastapi "uvicorn[standard]"
           Start Command:  uvicorn server:app --host 0.0.0.0 --port $PORT
"""
import json, random, time
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

app = FastAPI(title="Divan")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

# ---------- САЙТ (встроен в сервер) ----------
INDEX_HTML = r'''
<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Диван — смотрим вместе</title>
<link rel="icon" href="data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 100 100%22><text y=%22.9em%22 font-size=%2290%22>🛋️</text></svg>">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;700;800&family=Unbounded:wght@700;800&display=swap" rel="stylesheet">
<style>
:root{--bg:#14101F;--surface:#1F1930;--surface2:#2A2240;--coral:#FF6B5E;--butter:#FFC94D;--mint:#5EE0A0;--text:#F2EEFA;--muted:#9B93B3}
*{box-sizing:border-box;margin:0}
body{background:var(--bg);color:var(--text);font-family:Manrope,system-ui,sans-serif}
.hidden{display:none!important}
button{font:inherit}
input{width:100%;background:var(--surface);border:2px solid transparent;border-radius:16px;color:var(--text);padding:14px 16px;font:inherit;outline:none}
input:focus{border-color:var(--surface2)}
input::placeholder{color:var(--muted)}
#home{min-height:100vh;display:flex;align-items:center;justify-content:center;padding:24px}
.home-card{width:100%;max-width:420px;text-align:center}
.logo-emoji{font-size:56px}
.logo{font-family:Unbounded,sans-serif;font-size:44px;font-weight:800;margin:4px 0 8px}
.tagline{color:var(--muted);line-height:1.5;margin-bottom:28px}
#colors{display:flex;gap:10px;justify-content:center;margin:14px 0 22px}
.dot{width:32px;height:32px;border-radius:50%;cursor:pointer;border:3px solid transparent}
.dot.sel{border-color:var(--text)}
.btn{border:none;border-radius:16px;padding:15px 18px;font-weight:800;cursor:pointer;width:100%}
.btn.primary{background:var(--coral);color:var(--bg)}
.btn.ghost{background:transparent;color:var(--text);border:2px solid var(--surface2)}
.divider{display:flex;align-items:center;gap:12px;color:var(--muted);font-size:12px;margin:22px 0}
.divider::before,.divider::after{content:"";flex:1;height:1px;background:var(--surface2)}
.join-row{display:flex;gap:10px}
.join-row .btn{width:auto;padding:15px 22px}
#code{text-align:center;font-family:Unbounded,sans-serif;letter-spacing:6px;text-transform:uppercase}
#joinHint{color:var(--butter);font-size:13px;margin-bottom:10px;min-height:16px}
.err{color:var(--coral);margin-top:14px;min-height:20px;font-size:14px}
#room{display:flex;flex-direction:column;height:100vh}
header{display:flex;align-items:center;gap:12px;padding:10px 16px;border-bottom:1px solid var(--surface2)}
#back{background:none;border:none;color:var(--text);font-size:20px;cursor:pointer}
.logo-small{font-family:Unbounded,sans-serif;font-weight:700;font-size:15px}
#invite{background:var(--surface);border:none;color:var(--butter);border-radius:12px;padding:8px 12px;cursor:pointer;font-size:13px;font-weight:700}
.conn{margin-left:auto;color:var(--muted);font-size:12px;display:flex;align-items:center;gap:6px}
.conn::before{content:"";width:9px;height:9px;border-radius:50%;background:var(--coral)}
.conn.on::before{background:var(--mint)}
main{flex:1;display:grid;grid-template-columns:1fr 360px;min-height:0}
.stage{padding:16px;overflow-y:auto;min-height:0}
#playerWrap{position:relative;aspect-ratio:16/9;background:#000;border-radius:18px;overflow:hidden}
#player,#placeholder{position:absolute;inset:0;width:100%;height:100%}
#placeholder{display:flex;align-items:center;justify-content:center;text-align:center;color:var(--muted);background:var(--surface);line-height:1.7;font-size:15px}
.controls{display:flex;align-items:center;gap:10px;margin:12px 0}
.controls button{background:var(--surface);border:none;color:var(--coral);width:44px;height:44px;border-radius:50%;font-size:17px;cursor:pointer;flex:none}
#seek{flex:1;accent-color:var(--coral);padding:0;background:transparent}
.time{color:var(--muted);font-size:12px;font-variant-numeric:tabular-nums;flex:none}
.linkrow{display:flex;gap:10px;margin-bottom:12px}
.linkrow .btn{width:auto;flex:none}
#members{display:flex;gap:8px;flex-wrap:wrap}
.chip{background:var(--surface);border-radius:999px;padding:6px 12px;font-size:12px;font-weight:700}
.chat{display:flex;flex-direction:column;border-left:1px solid var(--surface2);min-height:0}
#messages{flex:1;min-height:0;overflow-y:auto;padding:14px;display:flex;flex-direction:column;gap:6px}
.sys{text-align:center;color:var(--muted);font-size:11px}
.msg{max-width:85%;background:var(--surface);border-radius:14px;padding:8px 12px;align-self:flex-start;display:flex;flex-direction:column}
.msg.own{align-self:flex-end;background:rgba(255,107,94,.16)}
.nick{font-size:11px;font-weight:800}
.txt{font-size:14px;word-break:break-word;white-space:pre-wrap}
#chatForm{display:flex;gap:8px;padding:12px;border-top:1px solid var(--surface2)}
#chatForm button{background:var(--coral);border:none;color:var(--bg);width:46px;flex:none;border-radius:14px;font-size:16px;cursor:pointer}
#toast{position:fixed;left:50%;bottom:24px;transform:translateX(-50%);background:var(--surface2);padding:12px 18px;border-radius:14px;font-size:14px;opacity:0;transition:opacity .3s;pointer-events:none;z-index:9}
#toast.show{opacity:1}
@media(max-width:900px){
  #room{height:auto;min-height:100vh}
  main{display:block}
  .chat{border-left:none;border-top:1px solid var(--surface2);height:46vh}
  .stage{padding:12px}
}
</style>
</head>
<body>

<div id="home">
  <div class="home-card">
    <div class="logo-emoji">🛋️</div>
    <h1 class="logo">диван</h1>
    <p class="tagline">Один фильм на всех.<br>Смотрите вместе, где бы вы ни были.</p>
    <input id="nick" maxlength="24" placeholder="Твоё имя" autocomplete="off">
    <div id="colors"></div>
    <button id="create" class="btn primary">Создать комнату 🍿</button>
    <div class="divider"><span>или войди по коду</span></div>
    <p id="joinHint"></p>
    <div class="join-row">
      <input id="code" maxlength="6" placeholder="КОД" autocomplete="off">
      <button id="join" class="btn ghost">Войти</button>
    </div>
    <p id="homeErr" class="err"></p>
  </div>
</div>

<div id="room" class="hidden">
  <header>
    <button id="back" title="Выйти">←</button>
    <span class="logo-small">🛋️ диван</span>
    <button id="invite">🔗 пригласить</button>
    <span id="conn" class="conn">связь…</span>
  </header>
  <main>
    <section class="stage">
      <div id="playerWrap">
        <div id="player"></div>
        <div id="placeholder">🍿<br>Вставь ссылку на YouTube — и начнём</div>
      </div>
      <div class="controls">
        <button id="playBtn" title="Плей/пауза у всех">▶</button>
        <span id="tCur" class="time">00:00</span>
        <input id="seek" type="range" min="0" max="1" value="0" step="0.1">
        <span id="tDur" class="time">00:00</span>
        <button id="resync" title="Подтянуть моё видео к общему">⟲</button>
      </div>
      <div class="linkrow">
        <input id="link" placeholder="Ссылка на YouTube…" autocomplete="off">
        <button id="loadBtn" class="btn primary">Включить</button>
      </div>
      <div id="members"></div>
    </section>
    <aside class="chat">
      <div id="messages"></div>
      <form id="chatForm">
        <input id="msg" maxlength="500" placeholder="Написать в чат…" autocomplete="off">
        <button type="submit">➤</button>
      </form>
    </aside>
  </main>
</div>

<div id="toast"></div>

<script>
'use strict';
const $ = (id) => document.getElementById(id);
const COLORS = ['#FF6B5E', '#FFC94D', '#5EE0A0', '#5EC8FF', '#B78CFF', '#FF8AD8'];
let myColor = localStorage.getItem('divan_color') || COLORS[0];
let myNick = localStorage.getItem('divan_nick') || '';
let ws = null, state = null, player = null, videoId = null, ytReady = false;
let offsetMs = 0, bestRtt = 1e9, pings = 0, ticks = 0;
let suppressUntil = 0, lastLocalEvent = 0, dragging = false;
let roomCode = null, leaving = false;

$('nick').value = myNick;
const colorsBox = $('colors');
COLORS.forEach((c) => {
  const d = document.createElement('div');
  d.className = 'dot' + (c === myColor ? ' sel' : '');
  d.style.background = c;
  d.onclick = () => {
    myColor = c;
    document.querySelectorAll('.dot').forEach((x) => x.classList.remove('sel'));
    d.classList.add('sel');
  };
  colorsBox.appendChild(d);
});

const urlRoom = new URLSearchParams(location.search).get('room');
if (urlRoom) {
  $('code').value = urlRoom.toUpperCase();
  $('joinHint').textContent = '🍿 Тебя позвали в комнату ' + urlRoom.toUpperCase();
  $('nick').focus();
}

function saveMe() {
  myNick = $('nick').value.trim() || 'Гость';
  localStorage.setItem('divan_nick', myNick);
  localStorage.setItem('divan_color', myColor);
}
function homeErr(t) { $('homeErr').textContent = t; }

$('create').onclick = async () => {
  saveMe(); homeErr('');
  try {
    const r = await fetch('/rooms', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: '{}' });
    enterRoom((await r.json()).code);
  } catch (e) { homeErr('Сервер недоступен 😔'); }
};

$('join').onclick = async () => {
  const c = $('code').value.trim().toUpperCase();
  if (c.length !== 6) return homeErr('Код комнаты — 6 символов');
  saveMe(); homeErr('');
  try {
    const r = await fetch('/rooms/' + c);
    if (!(await r.json()).exists) return homeErr('Комната не найдена 🤔');
    enterRoom(c);
  } catch (e) { homeErr('Сервер недоступен 😔'); }
};
$('code').addEventListener('keydown', (e) => { if (e.key === 'Enter') $('join').click(); });

function enterRoom(code) {
  roomCode = code;
  history.replaceState(null, '', '?room=' + code);
  $('home').classList.add('hidden');
  $('room').classList.remove('hidden');
  connect();
}

$('back').onclick = () => { leaving = true; location.href = location.pathname; };
window.addEventListener('beforeunload', () => { leaving = true; if (ws) ws.close(); });

$('invite').onclick = async () => {
  const url = location.origin + location.pathname + '?room=' + roomCode;
  try { await navigator.clipboard.writeText(url); toast('Ссылка скопирована — отправь другу 🍿'); }
  catch (e) { prompt('Скопируй ссылку-приглашение:', url); }
};

function connect() {
  const proto = location.protocol === 'https:' ? 'wss' : 'ws';
  ws = new WebSocket(proto + '://' + location.host + '/ws/' + roomCode +
    '?nick=' + encodeURIComponent(myNick) + '&color=' + encodeURIComponent(myColor));
  ws.onopen = () => setConn(true);
  ws.onmessage = (e) => onMsg(JSON.parse(e.data));
  ws.onclose = () => { setConn(false); if (!leaving) setTimeout(connect, 2000); };
  ws.onerror = () => ws.close();
}
function send(m) { if (ws && ws.readyState === 1) ws.send(JSON.stringify(m)); }
function setConn(on) {
  $('conn').classList.toggle('on', on);
  $('conn').textContent = on ? 'в эфире' : 'связь…';
}

function onMsg(m) {
  if (m.type === 'state') {
    state = m;
    renderMembers(m.members);
    if (m.chat) { $('messages').innerHTML = ''; m.chat.forEach(addChat); }
    applyState(true);
    if (pings < 3) { pings++; setTimeout(() => send({ type: 'ping', t0: Date.now() }), 250 * pings); }
  } else if (m.type === 'chat') addChat(m);
  else if (m.type === 'pong') {
    const t1 = Date.now(), rtt = t1 - m.t0;
    if (rtt >= 0 && rtt < bestRtt) { bestRtt = rtt; offsetMs = m.server_time + Math.floor(rtt / 2) - t1; }
  } else if (m.type === 'error') { alert(m.text); leaving = true; location.href = location.pathname; }
}

function expected() {
  if (!state) return 0;
  let p = state.base_pos;
  if (state.playing) p += (Date.now() + offsetMs - state.base_time) / 1000;
  return Math.max(0, p);
}

window.onYouTubeIframeAPIReady = () => { ytReady = true; ensurePlayer(); };

function ensurePlayer() {
  if (!ytReady || !state || !state.video_id) return;
  if (player) {
    if (videoId !== state.video_id) {
      videoId = state.video_id;
      suppress(2500);
      player.loadVideoById({ videoId: videoId, startSeconds: expected() });
    }
    return;
  }
  videoId = state.video_id;
  $('placeholder').style.display = 'none';
  suppress(2500);
  player = new YT.Player('player', {
    videoId: videoId,
    playerVars: { autoplay: 1, playsinline: 1, rel: 0, start: Math.floor(expected()) },
    events: { onReady: () => applyState(true), onStateChange: onPlayerState }
  });
}

function suppress(ms) { suppressUntil = Date.now() + (ms || 1500); }

function onPlayerState(e) {
  if (Date.now() < suppressUntil || !state) return;
  const S = YT.PlayerState;
  if (e.data === S.PAUSED) {
    lastLocalEvent = Date.now();
    send({ type: 'pause' });
  } else if (e.data === S.PLAYING) {
    lastLocalEvent = Date.now();
    const t = player.getCurrentTime();
    if (videoId === state.video_id && t - expected() > 2.5) send({ type: 'seek', position: t });
    if (!state.playing) send({ type: 'play' });
  } else if (e.data === S.ENDED) {
    send({ type: 'pause' });
  }
}

function applyState(force) {
  ensurePlayer();
  updatePlayBtn();
  if (!player || !player.getCurrentTime || !state || videoId !== state.video_id) return;
  const exp = expected();
  suppress();
  try {
    if (state.playing) {
      if (Math.abs(player.getCurrentTime() - exp) > (force ? 1.2 : 3)) player.seekTo(exp, true);
      player.playVideo();
    } else {
      if (Math.abs(player.getCurrentTime() - exp) > 0.4) player.seekTo(exp, true);
      player.pauseVideo();
    }
  } catch (e) {}
}

function updatePlayBtn() { $('playBtn').textContent = state && state.playing ? '⏸' : '▶'; }

$('playBtn').onclick = () => send({ type: state && state.playing ? 'pause' : 'play' });
$('resync').onclick = () => { lastLocalEvent = 0; suppressUntil = 0; applyState(true); toast('Подтянуто к общему времени ⟲'); };

const sk = $('seek');
sk.addEventListener('input', () => { dragging = true; $('tCur').textContent = fmt(+sk.value); });
sk.addEventListener('change', () => { dragging = false; send({ type: 'seek', position: +sk.value }); });

$('loadBtn').onclick = () => {
  const id = extractId($('link').value);
  if (!id) return toast('Не похоже на ссылку YouTube 🤔');
  send({ type: 'set_video', video_id: id });
  $('link').value = '';
};
$('link').addEventListener('keydown', (e) => { if (e.key === 'Enter') $('loadBtn').click(); });

function extractId(s) {
  s = s.trim();
  if (/^[A-Za-z0-9_-]+$/.test(s) && s.length === 11) return s;
  if (!/^https?:\/\//i.test(s)) s = 'https://' + s;
  try {
    const u = new URL(s);
    if (u.hostname === 'youtu.be') return u.pathname.slice(1, 12) || null;
    const v = u.searchParams.get('v');
    if (v) return v.slice(0, 11);
    const m = u.pathname.match(/\/(embed|shorts|live)\/([A-Za-z0-9_-]+)/);
    if (m) return m[2].slice(0, 11);
  } catch (e) {}
  return null;
}

setInterval(() => {
  if (!player || !player.getCurrentTime || !state) return;
  const dur = player.getDuration() || 0;
  const t = player.getCurrentTime() || 0;
  $('tDur').textContent = fmt(dur);
  sk.max = Math.max(1, dur);
  if (!dragging) { sk.value = Math.min(t, dur || t); $('tCur').textContent = fmt(t); }
  if (++ticks % 6 === 0) autoSync(t, dur);
}, 500);

function autoSync(t, dur) {
  if (!state || videoId !== state.video_id || dur <= 0) return;
  if (Date.now() < suppressUntil || Date.now() - lastLocalEvent < 3000) return;
  const exp = expected(), drift = t - exp;
  const ps = player.getPlayerState ? player.getPlayerState() : -1;
  if (state.playing) {
    if (ps === YT.PlayerState.PLAYING && Math.abs(drift) > 3) { suppress(); player.seekTo(exp, true); }
  } else if (ps === YT.PlayerState.PAUSED && Math.abs(drift) > 2) {
    lastLocalEvent = Date.now();
    send({ type: 'seek', position: t });
  }
}

$('chatForm').addEventListener('submit', (e) => {
  e.preventDefault();
  const t = $('msg').value.trim();
  if (!t) return;
  send({ type: 'chat', text: t });
  $('msg').value = '';
});

function addChat(m) {
  const box = $('messages');
  const div = document.createElement('div');
  if (m.system) {
    div.className = 'sys';
    div.textContent = m.text;
  } else {
    div.className = 'msg' + (m.nick === myNick ? ' own' : '');
    if (m.nick !== myNick) {
      const n = document.createElement('span');
      n.className = 'nick';
      n.style.color = m.color || COLORS[0];
      n.textContent = m.nick;
      div.appendChild(n);
    }
    const txt = document.createElement('span');
    txt.className = 'txt';
    txt.textContent = m.text;
    div.appendChild(txt);
  }
  box.appendChild(div);
  box.scrollTop = box.scrollHeight;
}

function renderMembers(list) {
  const box = $('members');
  box.innerHTML = '';
  (list || []).forEach((m) => {
    const chip = document.createElement('span');
    chip.className = 'chip';
    chip.style.color = m.color || COLORS[0];
    chip.textContent = (m.host ? '👑 ' : '') + m.nick;
    box.appendChild(chip);
  });
}

function fmt(sec) {
  sec = Math.max(0, Math.floor(sec || 0));
  const h = Math.floor(sec / 3600), m = Math.floor((sec % 3600) / 60), s = sec % 60;
  const mm = String(m).padStart(2, '0'), ss = String(s).padStart(2, '0');
  return h > 0 ? h + ':' + mm + ':' + ss : mm + ':' + ss;
}
let toastTimer = null;
function toast(t) {
  const el = $('toast');
  el.textContent = t;
  el.classList.add('show');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.remove('show'), 2500);
}

/* keepalive: пинг каждые 30с — соединение живо, бесплатный инстанс не засыпает во время просмотра */
setInterval(() => { if (ws && ws.readyState === 1) ws.send(JSON.stringify({ type: 'ping', t0: Date.now() })); }, 30000);
</script>
<script src="https://www.youtube.com/iframe_api"></script>
</body>
</html>
'''

# ---------- СЕРВЕР ----------
def now_ms() -> int:
    return int(time.time() * 1000)

ALPHABET = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"  # без похожих O/0, I/1

class Room:
    def __init__(self, code: str):
        self.code = code
        self.video_id: str | None = None
        self.playing = False
        self.base_pos = 0.0        # позиция видео (сек) в момент base_time
        self.base_time = now_ms()  # серверное время — источник истины
        self.members: dict = {}    # ws -> {"nick", "color"}; первый = хост
        self.chat: list = []       # последние 50 сообщений

    def position(self, t: int | None = None) -> float:
        t = now_ms() if t is None else t
        return max(0.0, self.base_pos + ((t - self.base_time) / 1000 if self.playing else 0))

    def state(self) -> dict:
        return {"type": "state", "code": self.code, "video_id": self.video_id,
                "playing": self.playing, "base_pos": self.base_pos,
                "base_time": self.base_time, "server_time": now_ms(),
                "members": [{"nick": m["nick"], "color": m["color"], "host": i == 0}
                            for i, m in enumerate(self.members.values())]}

    def add_chat(self, nick, color, text, system=False) -> dict:
        m = {"type": "chat", "nick": nick, "color": color, "text": text,
             "ts": now_ms(), "system": system}
        self.chat.append(m)
        self.chat = self.chat[-50:]
        return m

    def handle(self, nick: str, color: str, msg: dict):
        t = msg.get("type")
        if t == "ping":
            return [], {"type": "pong", "t0": msg.get("t0"), "server_time": now_ms()}
        if t == "chat":
            text = str(msg.get("text", ""))[:500].strip()
            return ([self.add_chat(nick, color, text)] if text else []), None
        if t in ("play", "pause"):
            self.base_pos = self.position()
            self.base_time = now_ms()
            self.playing = (t == "play")
            return [self.state()], None
        if t == "seek":
            self.base_pos = max(0.0, float(msg.get("position", 0)))
            self.base_time = now_ms()
            return [self.state()], None
        if t == "set_video":
            vid = str(msg.get("video_id", ""))[:20]
            if not vid:
                return [], None
            self.video_id, self.base_pos, self.base_time, self.playing = vid, 0.0, now_ms(), True
            return [self.add_chat(None, None, "🎬 Новое видео на экране", True), self.state()], None
        return [], None

    async def broadcast(self, msg: dict):
        data = json.dumps(msg, ensure_ascii=False)
        for ws in list(self.members):
            try:
                await ws.send_text(data)
            except Exception:
                pass

rooms: dict[str, Room] = {}

class CreateRoom(BaseModel):
    video_id: str | None = None

@app.get("/")
def index():
    return HTMLResponse(INDEX_HTML)

@app.get("/health")
def health():
    return {"ok": True, "app": "divan-one-file", "rooms": len(rooms)}

@app.post("/rooms")
def create_room(body: CreateRoom | None = None):
    while True:
        code = "".join(random.choices(ALPHABET, k=6))
        if code not in rooms:
            break
    r = Room(code)
    if body and body.video_id:
        r.video_id, r.playing = body.video_id, True
    rooms[code] = r
    return {"code": code}

@app.get("/rooms/{code}")
def room_info(code: str):
    r = rooms.get(code.upper())
    if not r:
        return {"exists": False}
    return {"exists": True, "members": len(r.members), "video_id": r.video_id}

@app.websocket("/ws/{code}")
async def ws_endpoint(ws: WebSocket, code: str, nick: str = "Гость", color: str = "#FF6B5E"):
    r = rooms.get(code.upper())
    await ws.accept()
    if not r:
        await ws.send_text(json.dumps({"type": "error", "text": "Комната не найдена"}, ensure_ascii=False))
        await ws.close()
        return
    nick = nick[:24] or "Гость"
    r.members[ws] = {"nick": nick, "color": color}
    await ws.send_text(json.dumps({**r.state(), "chat": r.chat}, ensure_ascii=False))
    await r.broadcast(r.add_chat(None, None, f"🛋️ {nick} на диване", True))
    await r.broadcast(r.state())
    try:
        while True:
            msg = json.loads(await ws.receive_text())
            broadcast, direct = r.handle(nick, color, msg)
            if direct:
                await ws.send_text(json.dumps(direct, ensure_ascii=False))
            for m in broadcast:
                await r.broadcast(m)
    except (WebSocketDisconnect, RuntimeError):
        pass
    finally:
        r.members.pop(ws, None)
        if r.members:
            await r.broadcast(r.add_chat(None, None, f"👋 {nick} ушёл с дивана", True))
            await r.broadcast(r.state())
        else:
            rooms.pop(r.code, None)