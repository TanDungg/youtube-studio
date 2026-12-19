import initWasm, {
  browser_token,
  classify_upload_status,
  normalize_device_id,
} from "./wasm/suno_wasm.js";

const API_BASE = "https://studio-api-prod.suno.com";
const AUTH_BASE = "https://auth.suno.com";
const CLERK_QS = "__clerk_api_version=2025-11-10&_clerk_js_version=5.117.0";
const ZERO_UUID = "00000000-0000-0000-0000-000000000000";

const $ = (id) => document.getElementById(id);
const logEl = $("log");
function log(msg) {
  const line = `[${new Date().toLocaleTimeString()}] ${msg}`;
  logEl.textContent += line + "\n";
  logEl.scrollTop = logEl.scrollHeight;
  console.log(line);
}
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

// ---------------------------------------------------------------- ui helpers
function uiStatus(mode) {
  const d = $("statusDot");
  if (d) d.dataset.mode = mode || "";
}
let uiTimer = null, uiStart = 0;
function uiProgressStart(total) {
  const w = $("progressWrap");
  if (!w) return;
  w.hidden = false;
  uiStart = Date.now();
  uiProgress(0, total);
  clearInterval(uiTimer);
  uiTimer = setInterval(() => {
    const el = $("progressElapsed");
    if (el) el.textContent = `Đã chạy ${Math.round((Date.now() - uiStart) / 1000)}s`;
  }, 500);
}
function uiProgress(done, total) {
  const pct = total > 0 ? Math.round((done / total) * 100) : 0;
  const bar = $("progressBar");
  if (bar) bar.style.width = pct + "%";
  const p = $("progressPct");
  if (p) p.textContent = pct + "%";
  const c = $("progressCount");
  if (c) c.textContent = total > 0 ? `${done}/${total} đoạn` : "";
}
function uiProgressStop() {
  clearInterval(uiTimer);
  uiTimer = null;
}

// ---------------------------------------------------------------- auth
let auth = null; // { jwt, deviceId, userId }

function jwtPayload(jwt) {
  try {
    const p = jwt.split(".")[1].replaceAll("-", "+").replaceAll("_", "/");
    return JSON.parse(atob(p.padEnd(p.length + ((4 - (p.length % 4)) % 4), "=")));
  } catch {
    return null;
  }
}

let authInFlight = null;
async function getAuth(force = false) {
  if (!force && auth) {
    const exp = jwtPayload(auth.jwt)?.exp;
    if (exp && exp * 1000 > Date.now() + 60_000) return auth;
  }
  // Parallel workers share one token refresh — never refresh twice at once.
  if (authInFlight) return authInFlight;
  authInFlight = doGetAuth().finally(() => { authInFlight = null; });
  return authInFlight;
}
async function doGetAuth() {
  const cookies = await chrome.cookies.getAll({ domain: "suno.com" });
  const pick = (name, prefer) => {
    const all = cookies.filter(
      (c) => c.name === name && typeof c.value === "string" && c.value.length > 0
    );
    all.sort((a, b) => {
      const rank = (d) => {
        const dom = d.replace(/^\./, "");
        return dom === prefer ? 0 : dom === "suno.com" ? 1 : 2;
      };
      return rank(a.domain) - rank(b.domain);
    });
    return all[0] ?? null;
  };
  const client = pick("__client", "auth.suno.com");
  if (!client) throw new Error("Không thấy cookie phiên Suno (__client). Hãy đăng nhập suno.com trong trình duyệt này trước.");
  const anon = pick("ajs_anonymous_id", "suno.com");
  let deviceId = ZERO_UUID;
  if (anon) {
    const cleaned = anon.value.replaceAll("%22", '"').replace(/^["']|["']$/g, "").trim();
    try { deviceId = normalize_device_id(cleaned) || ZERO_UUID; } catch { deviceId = cleaned || ZERO_UUID; }
  }
  const clientRes = await fetch(`${AUTH_BASE}/v1/client?${CLERK_QS}`, { credentials: "include" });
  if (!clientRes.ok) throw new Error(`Clerk /v1/client lỗi HTTP ${clientRes.status}`);
  const clientJson = await clientRes.json();
  const sessionId =
    clientJson?.response?.last_active_session_id ?? clientJson?.response?.sessions?.[0]?.id;
  if (!sessionId) throw new Error("Không thấy phiên Suno đang hoạt động. Hãy đăng nhập suno.com trước.");
  const tokRes = await fetch(
    `${AUTH_BASE}/v1/client/sessions/${encodeURIComponent(sessionId)}/tokens?${CLERK_QS}`,
    { method: "POST", credentials: "include" }
  );
  if (!tokRes.ok) throw new Error(`Clerk tạo token lỗi HTTP ${tokRes.status}`);
  const tokJson = await tokRes.json();
  const jwt = tokJson?.jwt ?? tokJson?.response?.jwt;
  if (!jwt) throw new Error("Suno không trả JWT. Phiên có thể đã hết hạn — đăng nhập lại suno.com.");
  const userId = jwtPayload(jwt)?.["suno.com/claims/user_id"] ?? null;
  auth = { jwt, deviceId, userId };
  return auth;
}

function authHeaders() {
  return {
    authorization: `Bearer ${auth.jwt}`,
    "browser-token": browser_token(BigInt(Date.now())),
    "device-id": auth.deviceId || ZERO_UUID,
  };
}

// ---------------------------------------------------------------- api
let cooldownUntil = 0; // shared by all parallel workers: one 429 pauses the whole group
async function api(path, { method = "GET", body = null, retries = 5 } = {}) {
  let lastErr = null;
  let rateHits = 0;
  for (let attempt = 0; attempt <= retries; attempt++) {
    const cd = cooldownUntil - Date.now();
    if (cd > 0) await sleep(cd);
    const res = await fetch(API_BASE + path, {
      method,
      headers: { ...authHeaders(), ...(body ? { "content-type": "application/json" } : {}) },
      body: body ? JSON.stringify(body) : undefined,
    });
    if (res.status === 429) {
      rateHits++;
      const text = await res.text().catch(() => "");
      if (rateHits > 12) {
        throw new Error(`API ${method} ${path} → HTTP 429 (đã chờ và thử lại nhiều lần vẫn bị giới hạn): ${text.slice(0, 200)}`);
      }
      const ra = Number(res.headers.get("retry-after"));
      const wait = Number.isFinite(ra) && ra > 0 ? ra * 1000 : Math.min(60_000, 10_000 * rateHits);
      cooldownUntil = Date.now() + wait;
      log(`Bị giới hạn tốc độ (429) — cả nhóm dừng chờ ${Math.round(wait / 1000)}s rồi chạy tiếp…`);
      attempt--; // a 429 does not consume the normal retry budget
      continue;
    }
    if (res.status === 401 && attempt === 0) {
      log("Phiên hết hạn, lấy lại token…");
      await getAuth(true);
      continue;
    }
    if (!res.ok) {
      const text = await res.text().catch(() => "");
      throw new Error(`API ${method} ${path} → HTTP ${res.status}: ${text.slice(0, 300)}`);
    }
    const text = await res.text();
    if (!text) return null;
    try { return JSON.parse(text); } catch { return text; }
  }
  throw lastErr ?? new Error(`API ${path} thất bại sau nhiều lần thử`);
}
const unwrap = (j) => j?.response ?? j;

// ---------------------------------------------------------------- audio split
function encodeWav(channels, sampleRate) {
  const nCh = channels.length;
  const len = channels[0].length;
  const bytes = 44 + len * nCh * 2;
  const buf = new ArrayBuffer(bytes);
  const v = new DataView(buf);
  const wstr = (off, s) => { for (let i = 0; i < s.length; i++) v.setUint8(off + i, s.charCodeAt(i)); };
  wstr(0, "RIFF"); v.setUint32(4, bytes - 8, true); wstr(8, "WAVE");
  wstr(12, "fmt "); v.setUint32(16, 16, true); v.setUint16(20, 1, true);
  v.setUint16(22, nCh, true); v.setUint32(24, sampleRate, true);
  v.setUint32(28, sampleRate * nCh * 2, true); v.setUint16(32, nCh * 2, true);
  v.setUint16(34, 16, true); wstr(36, "data"); v.setUint32(40, len * nCh * 2, true);
  let off = 44;
  for (let i = 0; i < len; i++) {
    for (let c = 0; c < nCh; c++) {
      const s = Math.max(-1, Math.min(1, channels[c][i]));
      v.setInt16(off, Math.round(s * 32767), true);
      off += 2;
    }
  }
  return new Blob([buf], { type: "audio/wav" });
}

async function decodeFile(file) {
  const raw = await file.arrayBuffer();
  const ctx = new OfflineAudioContext(2, 1, 44100);
  const audio = await ctx.decodeAudioData(raw);
  const sr = audio.sampleRate;
  const nCh = Math.min(2, audio.numberOfChannels);
  const chans = [];
  for (let c = 0; c < nCh; c++) chans.push(audio.getChannelData(c));
  return { chans, sr, total: audio.length, totalSec: audio.length / sr };
}
const sliceBlob = (decoded, start, end) =>
  encodeWav(decoded.chans.map((ch) => ch.slice(start, end)), decoded.sr);

// Find part clips already in the library from an earlier (interrupted) run,
// keyed by part number ("6", "6a", ...) so a re-run can reuse them.
const partKey = (text) => {
  const m = /part\s*(\d+)\s*([a-z])?/i.exec(text ?? "");
  return m ? `${Number(m[1])}${(m[2] ?? "").toLowerCase()}` : null;
};
async function fetchPartLibrary(title) {
  const map = new Map();
  const samples = [];
  if (!auth?.userId) return { map, samples };
  const norm = (s) => (s ?? "").toLowerCase().replace(/[^a-z0-9]+/g, " ").trim();
  const titleNorm = norm(title);
  let cursor = null;
  for (let page = 0; page < 8; page++) {
    const body = { filters: { user: { presence: "True", userId: auth.userId } }, limit: 50 };
    if (cursor) body.cursor = cursor;
    const feed = unwrap(await api("/api/feed/v3", { method: "POST", body }));
    const clips = feed?.clips ?? [];
    for (const c of clips) {
      if (!norm(c?.title).startsWith(titleNorm)) continue;
      const key = partKey(c?.title);
      if (!key) continue;
      if (samples.length < 3) samples.push(c.title);
      if (!map.has(key)) {
        const dur = Number(c?.duration ?? c?.metadata?.duration);
        map.set(key, {
          clipId: c.id,
          durationSec: Number.isFinite(dur) && dur > 0 ? dur : null,
          audioUrl: c?.audio_url ?? null,
        });
      }
    }
    cursor = typeof feed?.next_cursor === "string" ? feed.next_cursor : null;
    if (!cursor || clips.length === 0) break;
  }
  return { map, samples };
}

// Upload one frame range; if Suno rejects it at processing, retry once,
// then recursively split the range in half (variable split) down to ~1.2s.
async function uploadRange(decoded, start, end, title, label, reuse) {
  const durSec = (end - start) / decoded.sr;
  const key = partKey(label);
  const hit = key ? reuse?.get(key) : null;
  if (hit) {
    log(`Đoạn ${label}: dùng lại clip đã up ở lượt trước (${hit.clipId.slice(0, 8)}…).`);
    return [{ clipId: hit.clipId, durationSec: durSec }];
  }
  const blob = sliceBlob(decoded, start, end);
  try {
    const clipId = await uploadPart({ blob, durationSec: durSec }, `${title} — ${label}.wav`);
    return [{ clipId, durationSec: durSec }];
  } catch (e) {
    if (!/từ chối ở khâu xử lý/.test(e.message)) throw e;
    log(`Đoạn ${label} (${durSec.toFixed(1)}s) bị từ chối — thử lại nguyên đoạn…`);
    try {
      const clipId = await uploadPart({ blob, durationSec: durSec }, `${title} — ${label}.wav`);
      return [{ clipId, durationSec: durSec }];
    } catch (e2) {
      if (!/từ chối ở khâu xử lý/.test(e2.message)) throw e2;
      if (durSec <= 2.4) throw new Error(`Đoạn ${label} dài ${durSec.toFixed(1)}s vẫn bị từ chối sau khi cắt nhỏ — dừng.`);
      const mid = start + Math.floor((end - start) / 2);
      log(`Cắt đôi đoạn ${label} và up lại từng nửa…`);
      const left = await uploadRange(decoded, start, mid, title, `${label}a`, reuse);
      const right = await uploadRange(decoded, mid, end, title, `${label}b`, reuse);
      return [...left, ...right];
    }
  }
}

// ---------------------------------------------------------------- part upload
async function uploadPart(part, fileName) {
  // 1) presigned upload instructions
  const instr = unwrap(await api("/api/uploads/audio/", { method: "POST", body: { extension: "wav" } }));
  const upId = instr?.id, upUrl = instr?.url, fields = instr?.fields;
  if (!upId || !upUrl || !fields) throw new Error("Suno không trả lệnh upload hợp lệ.");
  // 2) transfer to storage
  const form = new FormData();
  for (const [k, val] of Object.entries(fields)) form.append(k, String(val));
  const ctype = fields["Content-Type"] || "audio/wav";
  form.append("file", new File([part.blob], fileName, { type: ctype }));
  const put = await fetch(upUrl, { method: "POST", body: form });
  if (!put.ok) throw new Error(`Đẩy file lên kho Suno lỗi HTTP ${put.status}`);
  // 3) finish
  await api(`/api/uploads/audio/${encodeURIComponent(upId)}/upload-finish/`, {
    method: "POST",
    body: { upload_type: "studio_file_upload", upload_filename: fileName },
  });
  // 4) wait for moderation/processing
  const deadline = Date.now() + 180_000;
  for (;;) {
    const st = unwrap(await api(`/api/uploads/audio/${encodeURIComponent(upId)}/`));
    const status = typeof st?.status === "string" ? st.status : "";
    let cls = "";
    try { cls = classify_upload_status(status); } catch { cls = ""; }
    if (cls === "complete" || status === "complete") break;
    if (cls === "failed") throw new Error(`Đoạn bị Suno từ chối ở khâu xử lý (status: ${status}).`);
    if (Date.now() > deadline) throw new Error("Suno xử lý đoạn quá 180 giây.");
    await sleep(4000);
  }
  // 5) initialize library clip
  const init = unwrap(await api(`/api/uploads/audio/${encodeURIComponent(upId)}/initialize-clip/`, {
    method: "POST",
    body: { user_reviewed_tags: true },
  }));
  const clipId = init?.clip_id;
  if (!clipId) throw new Error("Suno không trả clip_id cho đoạn.");
  return clipId;
}

// ---------------------------------------------------------------- studio assembly
const CLIP_DEFAULTS = {
  type: "audio", streaming: false, mute: false, reversed: false,
  fadeInBeats: 0, fadeOutBeats: 0, fadeInCurve: 1, fadeOutCurve: 1,
  transposition: 0, formantCorrection: 0, amplitude: 1,
};
function newTrack(id) {
  const band = (type, enabled, frequency) => ({ type, enabled, frequency, gain: 0, q: 0.707 });
  return {
    type: "audio", id, input: null, color: "#02AF4A", name: "Audio Track",
    clips: [], clipCreationIntents: [], height: 86, solo: false, mute: false,
    arm: false, amplitude: 1, balance: 0, instrument: { type: "song" },
    soloTakeLaneId: null, takeLanesExpanded: false, takeLanes: [],
    eq: {
      enabled: true,
      band1: band("highpass", false, 60), band2: band("lowshelf", true, 160),
      band3: band("peaking", true, 450), band4: band("peaking", true, 1200),
      band5: band("highshelf", true, 3200), band6: band("lowpass", false, 8800),
    },
    signalChain: [], routingMode: "linear",
  };
}
function normalizeState(state, bps) {
  return {
    amplitude: 1, sections: {}, lyricsCorrectionsByClipId: {},
    metronome: { enabled: false, amplitude: 1 }, midiNotePreviewEnabled: true,
    markersRegistry: {},
    timeSignatureChanges: [{ startBeats: 0, subdivisionsPerBar: 4, beatsPerSubdivision: 1 }],
    loop: { enabled: false, startBeats: 0, endBeats: 0 },
    songFadeInBeats: 0, songFadeOutBeats: 0,
    layout: {
      editorPanelType: null,
      midiAutomationLaneId: { category: "noteProperty", property: "velocity" },
      midiAutomationLaneHeight: 24, arrangementEditorHeight: 280,
    },
    editorPointerModes: { audio: "select", midi: "select" },
    masterSignalChain: [], midiControllerSignalChain: [], masterRoutingMode: "linear",
    routing: {},
    ...state,
    timing: { ...(state?.timing ?? {}) },
    selection: { anchorBeats: 0, focusBeats: 0, trackIds: [], focusedTrackId: null },
    tracks: state?.tracks ?? [],
  };
}
function arrange(state, { seedClipId, seedTitle, seedDurationSec, parts }) {
  const rawBps = state?.timing?.bps;
  const bps = Number.isFinite(rawBps) && rawBps >= 0.3 && rawBps <= 5 ? rawBps : 2;
  const u = normalizeState(structuredClone(state ?? {}), bps);
  if (!Array.isArray(u.tracks)) u.tracks = [];
  let track = u.tracks.find((w) => w?.type === "audio" && Array.isArray(w.clips));
  const created = !track;
  if (!track) { track = newTrack(crypto.randomUUID()); u.tracks.push(track); }
  if (created) u.timing = { type: "follow-track", fallbackBPS: bps, trackId: track.id };
  else if (u.timing?.type === "follow-track") u.timing = { fallbackBPS: bps, trackId: track.id, ...u.timing };
  else u.timing = { bpsAutomation: [], ...u.timing, bps, type: "manual", lockBPS: true };

  const wanted = new Map([[seedClipId, { number: 1, title: seedTitle || "Part 1", durationSec: seedDurationSec }]]);
  for (const p of parts) wanted.set(p.clipId, { number: p.number, title: p.title, durationSec: p.durationSec });

  const existing = new Map();
  const others = [];
  for (const clip of track.clips) {
    const aid = clip?.asset?.id;
    if (aid && wanted.has(aid)) existing.set(aid, clip);
    else others.push(clip);
  }
  let cursor = existing.size
    ? Math.min(...[...existing.values()].map((w) => (Number.isFinite(w.startBeats) ? w.startBeats : 0)))
    : others.reduce((acc, c) => (Number.isFinite(c?.endBeats) ? Math.max(acc, c.endBeats) : acc), 0);

  const ordered = [...wanted.entries()].map(([clipId, meta]) => ({ clipId, ...meta }))
    .sort((a, b) => a.number - b.number);
  const placed = [];
  let changed = false;
  for (const item of ordered) {
    const prev = existing.get(item.clipId);
    const durBeats = Number.isFinite(item.durationSec) && item.durationSec > 0
      ? item.durationSec * bps
      : prev && Number.isFinite(prev.endBeats) && Number.isFinite(prev.startBeats)
        ? prev.endBeats - prev.startBeats
        : null;
    if (!(durBeats > 0)) throw new Error(`Đoạn ${item.number} không có độ dài đo được, không xếp được.`);
    const start = cursor, end = cursor + durBeats;
    if (!prev) changed = true;
    else if (prev.startBeats !== start || prev.endBeats !== end) changed = true;
    placed.push({
      ...CLIP_DEFAULTS, ...(prev ?? {}),
      id: prev?.id ?? crypto.randomUUID(),
      asset: { type: "clip", id: item.clipId },
      name: item.title, color: track.color || "#02AF4A",
      startBeats: start, endBeats: end, readStartBeats: 0,
      loop: { enabled: false, startBeats: 0, endBeats: durBeats },
      warp: { enabled: false, awaitingAnalysis: false, markersHash: null },
    });
    cursor = end;
  }
  track.clips = [...others, ...placed];
  return { state: u, changed };
}
const totalBeats = (state) =>
  (Array.isArray(state?.tracks) ? state.tracks : [])
    .flatMap((t) => (Array.isArray(t?.clips) ? t.clips : []))
    .reduce((acc, c) => (Number.isFinite(c?.endBeats) ? Math.max(acc, c.endBeats) : acc), 0);
function downbeats(endBeats, bps) {
  const out = [];
  const n = Math.min(72000, Math.ceil(endBeats));
  for (let s = 0; s < n; s++) out.push([s / bps, (s % 4) + 1]);
  return out;
}

async function assemble({ seed, parts, title }) {
  log("Tạo project Studio từ đoạn đầu…");
  const proj = unwrap(await api(`/api/studio/create-or-load-project-for-clip/${encodeURIComponent(seed.clipId)}`, { method: "POST" }));
  const projectId = proj?.id;
  if (!projectId) throw new Error("Suno không trả project id.");
  const getProject = async () => unwrap(await api(`/api/studio/project/${encodeURIComponent(projectId)}`));
  let project = await getProject();
  const { state, changed } = arrange(project.state, {
    seedClipId: seed.clipId, seedTitle: title,
    seedDurationSec: seed.durationSec,
    parts: parts.slice(1).map((p) => ({ clipId: p.clipId, number: p.number, title: p.title, durationSec: p.durationSec })),
  });
  if (changed) {
    log("Xếp các đoạn lên timeline và lưu project…");
    await api("/api/studio/save-project", {
      method: "POST",
      body: { project_id: projectId, state, title },
    });
  }
  const expectOrder = [seed.clipId, ...parts.slice(1).map((p) => p.clipId)];
  for (let check = 0; check < 3; check++) {
    project = await getProject();
    const placedIds = (project.state?.tracks ?? [])
      .flatMap((t) => (Array.isArray(t?.clips) ? t.clips : []))
      .filter((c) => expectOrder.includes(c?.asset?.id))
      .sort((a, b) => (a.startBeats ?? 0) - (b.startBeats ?? 0))
      .map((c) => c.asset.id);
    if (placedIds.length === expectOrder.length && placedIds.every((id, i) => id === expectOrder[i])) break;
    if (check === 2) throw new Error(`Suno chỉ giữ ${placedIds.length}/${expectOrder.length} đoạn trên timeline. Đóng mọi tab Suno Studio đang mở rồi thử lại.`);
    await sleep(2000);
  }
  log("Xuất bản hoàn chỉnh từ Studio…");
  const end = totalBeats(project.state);
  const bpsRaw = project.state?.timing?.bps ?? project.state?.timing?.fallbackBPS;
  const bps = Number.isFinite(bpsRaw) && bpsRaw >= 0.3 && bpsRaw <= 5 ? bpsRaw : 2;
  const rendered = unwrap(await api("/api/studio/render-state", {
    method: "POST",
    body: {
      title: title ?? "", lyrics: "", tags: "", negative_tags: "",
      style_summary: "", caption: "", state: project.state,
      start_beats: 0, end_beats: end, project_id: "default",
      studio_project_id: projectId,
      ...(project.latest_version_id ? { studio_project_version_id: project.latest_version_id } : {}),
      web_client_pathname: "/studio",
      downbeats: downbeats(end, bps),
      export_mode: "fullsong_export", generate_midi_preview: false,
    },
  }));
  const renderedId = rendered?.id;
  if (!renderedId) throw new Error("Suno không trả bài đã xuất.");
  log("Đang chờ Suno render xong…");
  const deadline = Date.now() + 600_000;
  for (;;) {
    const feed = unwrap(await api("/api/feed/v3", {
      method: "POST",
      body: { filters: { ids: { presence: "True", clipIds: [renderedId] } }, limit: 1 },
    }));
    const clip = (feed?.clips ?? []).find((c) => c?.id === renderedId) ?? null;
    if (clip && (clip.status === "complete" || clip.audio_url)) return { renderedId, clip };
    if (Date.now() > deadline) throw new Error("Suno render quá 10 phút. Mở suno.com kiểm tra sau.");
    await sleep(5000);
  }
}

// ---------------------------------------------------------------- join-only (assemble parts already in the library)
async function measureDuration(audioUrl) {
  const raw = await (await fetch(audioUrl)).arrayBuffer();
  const ctx = new OfflineAudioContext(2, 1, 44100);
  const audio = await ctx.decodeAudioData(raw);
  return audio.duration;
}
function resolvePartKeys(map) {
  const nums = [...map.keys()].map((k) => parseInt(k, 10)).filter(Number.isFinite);
  if (!nums.length) return { keys: [] };
  const maxN = Math.max(...nums);
  const rec = (key) => {
    if (map.has(key)) return [key];
    const a = rec(key + "a"), b = rec(key + "b");
    return a && b ? [...a, ...b] : null;
  };
  const keys = [];
  for (let n = 1; n <= maxN; n++) {
    const r = rec(String(n));
    if (!r) return { keys: null, missing: n };
    keys.push(...r);
  }
  return { keys };
}
async function joinFromLibrary(title) {
  title = (title ?? "").trim();
  if (!title) { log("Chưa có tên bài — điền ô tiêu đề trước."); return; }
  $("run").disabled = true; $("join").disabled = true;
  uiStatus("busy");
  try {
    await getAuth(true);
    log(`Quét thư viện tìm các đoạn của "${title}"…`);
    const { map } = await fetchPartLibrary(title);
    const { keys, missing } = resolvePartKeys(map);
    if (!keys) { log(missing ? `Thiếu đoạn số ${missing} trong thư viện — chưa ghép được.` : "Không tìm thấy đoạn nào trong thư viện."); return; }
    log(`Đủ ${keys.length} đoạn. Đang xác định độ dài từng đoạn…`);
    const parts = [];
    for (let i = 0; i < keys.length; i++) {
      const entry = map.get(keys[i]);
      let dur = entry.durationSec;
      if (!(dur > 0)) {
        if (!entry.audioUrl) throw new Error(`Đoạn ${keys[i]} không có độ dài cũng không có link audio để đo.`);
        dur = await measureDuration(entry.audioUrl);
      }
      parts.push({ clipId: entry.clipId, durationSec: dur, number: i + 1, title: i === 0 ? title : `Part ${i + 1}` });
    }
    const { renderedId } = await assemble({ seed: parts[0], parts, title });
    log("Dọn các đoạn lẻ vào thùng rác…");
    try {
      await api("/api/gen/trash", { method: "POST", body: { trash: true, clip_ids: parts.map((p) => p.clipId) } });
    } catch (e) {
      log(`Dọn đoạn lẻ không trọn vẹn (${e.message}) — bài chính đã xong.`);
    }
    uiStatus("ok");
    log(`XONG! Bài hát: https://suno.com/song/${renderedId}`);
    $("account").innerHTML = `Hoàn tất: <a href="https://suno.com/song/${renderedId}" target="_blank">https://suno.com/song/${renderedId}</a>`;
  } catch (e) {
    uiStatus("err");
    log(`LỖI: ${e.message}`);
  } finally {
    $("run").disabled = false; $("join").disabled = false;
  }
}

// ---------------------------------------------------------------- download by link
const songIdFrom = (text) => {
  const m = /[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}/i.exec(text ?? "");
  return m ? m[0].toLowerCase() : null;
};
const slugify = (s) =>
  (s ?? "").normalize("NFKD").replace(/[\u0300-\u036f]/g, "").replace(/[^a-zA-Z0-9]+/g, "_").replace(/^_+|_+$/g, "").slice(0, 80);
async function clipTitle(id) {
  try {
    const feed = unwrap(await api("/api/feed/v3", {
      method: "POST",
      body: { filters: { ids: { presence: "True", clipIds: [id] } }, limit: 1 },
    }));
    return (feed?.clips ?? []).find((c) => c?.id === id)?.title ?? null;
  } catch { return null; }
}
async function saveBlob(blob, filename) {
  const url = URL.createObjectURL(blob);
  try {
    await chrome.downloads.download({ url, filename, saveAs: false });
  } catch {
    const a = document.createElement("a");
    a.href = url; a.download = filename; a.click();
  }
  setTimeout(() => URL.revokeObjectURL(url), 60_000);
}
async function downloadSongs() {
  const lines = ($("dllinks").value || "").split(/\n+/).map((s) => s.trim()).filter(Boolean);
  const ids = [...new Set(lines.map(songIdFrom).filter(Boolean))];
  if (!ids.length) { log("Chưa có link hợp lệ — dán link dạng https://suno.com/song/… vào ô tải nhạc trước."); return; }
  const fmt = $("dlfmt").value === "wav" ? "wav" : "mp3";
  $("dlbtn").disabled = true;
  uiStatus("busy");
  uiProgressStart(ids.length);
  let okCount = 0;
  try {
    await getAuth(true);
    for (let i = 0; i < ids.length; i++) {
      const id = ids[i];
      try {
        const title = await clipTitle(id);
        const name = (slugify(title) || id) + "." + fmt;
        log(`Đang tải ${title ? `"${title}"` : id}…`);
        const res = await fetch(`https://cdn1.suno.ai/${id}.mp3`);
        if (!res.ok) throw new Error(`CDN trả HTTP ${res.status} (bài có thể không công khai).`);
        let blob = await res.blob();
        if (fmt === "wav") {
          const raw = await blob.arrayBuffer();
          const ctx = new OfflineAudioContext(2, 1, 44100);
          const audio = await ctx.decodeAudioData(raw);
          const chans = [];
          for (let c = 0; c < Math.min(2, audio.numberOfChannels); c++) chans.push(audio.getChannelData(c));
          blob = encodeWav(chans, audio.sampleRate);
        }
        await saveBlob(blob, name);
        okCount++;
        log(`Đã tải xong: ${name}`);
      } catch (e) {
        log(`Bài ${id}: LỖI — ${e.message}`);
      }
      uiProgress(i + 1, ids.length);
    }
    uiStatus(okCount ? "ok" : "err");
    log(`Tải nhạc xong: ${okCount}/${ids.length} bài.`);
  } catch (e) {
    uiStatus("err");
    log(`LỖI: ${e.message}`);
  } finally {
    uiProgressStop();
    $("dlbtn").disabled = false;
  }
}

// ---------------------------------------------------------------- main
async function run() {
  const file = $("file").files?.[0];
  if (!file) { log("Chưa chọn file."); return; }
  const partSec = Math.min(30, Math.max(2, Number($("partsec").value) || 5));
  const title = ($("title").value || file.name.replace(/\.[^.]+$/, "")).trim();
  $("run").disabled = true;
  try {
    await getAuth(true);
    log(`Đã có phiên Suno (user ${auth.userId ?? "?"}).`);
    log(`Đang đọc và cắt "${file.name}" thành đoạn ${partSec}s…`);
    const decoded = await decodeFile(file);
    const partFrames = Math.max(1, Math.round(partSec * decoded.sr));
    const ranges = [];
    for (let s = 0; s < decoded.total; s += partFrames) ranges.push([s, Math.min(decoded.total, s + partFrames)]);
    log(`Tổng ${decoded.totalSec.toFixed(1)}s → ${ranges.length} đoạn. Bắt đầu upload…`);
    uiStatus("busy");
    uiProgressStart(ranges.length);
    const { map: reuse, samples } = await fetchPartLibrary(title);
    if (reuse.size) {
      log(`Tìm thấy ${reuse.size} đoạn đã up ở lượt trước — các đoạn số: ${[...reuse.keys()].sort((a, b) => parseInt(a) - parseInt(b)).join(", ")}`);
      if (samples.length) log(`Tên clip mẫu trong thư viện: ${samples.map((s) => `"${s}"`).join(" · ")}`);
    }
    const conc = Math.min(6, Math.max(1, Number($("conc")?.value) || 3));
    log(`Upload song song ${conc} đoạn cùng lúc…`);
    const perRange = new Array(ranges.length).fill(null);
    const failures = [];
    let nextIdx = 0, doneCount = 0;
    const worker = async () => {
      for (;;) {
        const i = nextIdx++;
        if (i >= ranges.length) return;
        try {
          perRange[i] = await uploadRange(decoded, ranges[i][0], ranges[i][1], title, `part ${String(i + 1).padStart(2, "0")}`, reuse);
          log(`Đoạn ${i + 1} xong.`);
        } catch (e) {
          failures.push(i);
          log(`Đoạn ${i + 1} lỗi (${e.message}) — ghi lại để thử lại ở cuối, vẫn chạy tiếp các đoạn khác.`);
        }
        doneCount++;
        log(`Tiến độ ${doneCount}/${ranges.length} đoạn.`);
        uiProgress(doneCount, ranges.length);
      }
    };
    await Promise.all(Array.from({ length: Math.min(conc, ranges.length) }, () => worker()));
    for (const i of failures.splice(0)) {
      log(`Thử lại đoạn ${i + 1} — chạy một mình, chậm rãi…`);
      try {
        perRange[i] = await uploadRange(decoded, ranges[i][0], ranges[i][1], title, `part ${String(i + 1).padStart(2, "0")}`, reuse);
        log(`Đoạn ${i + 1} xong ở lần thử lại.`);
      } catch (e) {
        failures.push(i);
        log(`Đoạn ${i + 1} vẫn lỗi: ${e.message}`);
      }
    }
    if (failures.length) {
      throw new Error(`Còn ${failures.length} đoạn chưa up được: ${failures.map((i) => i + 1).join(", ")}. Các đoạn đã xong vẫn nằm trong thư viện — chạy lại đúng file này + đúng tên bài, extension sẽ tự dùng lại và chỉ up phần còn thiếu.`);
    }
    const flat = perRange.flat();
    const done = flat.map((c, i) => ({
      ...c,
      number: i + 1,
      title: i === 0 ? title : `Part ${i + 1}`,
    }));
    const { renderedId } = await assemble({ seed: done[0], parts: done, title });
    log("Dọn các đoạn lẻ vào thùng rác…");
    try {
      await api("/api/gen/trash", {
        method: "POST",
        body: { trash: true, clip_ids: done.map((p) => p.clipId) },
      });
    } catch (e) {
      log(`Dọn đoạn lẻ không trọn vẹn (${e.message}) — bài chính đã xong, có thể xoá tay sau.`);
    }
    uiProgress(ranges.length, ranges.length);
    uiStatus("ok");
    log(`XONG! Bài hát: https://suno.com/song/${renderedId}`);
    $("account").innerHTML = `Hoàn tất: <a href="https://suno.com/song/${renderedId}" target="_blank">https://suno.com/song/${renderedId}</a>`;
  } catch (e) {
    uiStatus("err");
    log(`LỖI: ${e.message}`);
  } finally {
    uiProgressStop();
    $("run").disabled = false;
  }
}

// ---------------------------------------------------------------- boot
(async () => {
  try {
    const bytes = await (await fetch(chrome.runtime.getURL("wasm/suno_wasm_bg.wasm"))).arrayBuffer();
    await initWasm({ module_or_path: bytes });
    await getAuth(true);
    uiStatus("ok");
    $("account").textContent = `Đã đăng nhập Suno (user ${auth.userId ?? "?"}). Chọn file rồi bấm Upload.`;
    $("run").disabled = false;
    $("join").disabled = false;
  } catch (e) {
    uiStatus("err");
    $("account").textContent = `Chưa sẵn sàng: ${e.message}`;
  }
  $("file").addEventListener("change", () => {
    const f = $("file").files?.[0];
    if (!f) return;
    if (!$("title").value) $("title").value = f.name.replace(/\.[^.]+$/, "");
    const info = $("fileInfo");
    if (info) info.textContent = `🎵 ${f.name} · ${(f.size / 1048576).toFixed(1)} MB`;
  });
  $("run").addEventListener("click", run);
  $("join").addEventListener("click", () => joinFromLibrary($("title").value));
  $("dlbtn").addEventListener("click", downloadSongs);
  window.SunoJoin = { join: (t) => joinFromLibrary(t ?? $("title").value) };
  const dz = $("dropzone");
  if (dz) {
    ["dragenter", "dragover"].forEach((ev) =>
      dz.addEventListener(ev, (e) => { e.preventDefault(); dz.classList.add("dragover"); }));
    ["dragleave", "drop"].forEach((ev) =>
      dz.addEventListener(ev, (e) => { e.preventDefault(); dz.classList.remove("dragover"); }));
    dz.addEventListener("click", () => $("file").click());
    dz.addEventListener("drop", (e) => {
      const f = e.dataTransfer?.files?.[0];
      if (!f) return;
      const dt = new DataTransfer();
      dt.items.add(f);
      $("file").files = dt.files;
      $("file").dispatchEvent(new Event("change"));
    });
  }
})();
