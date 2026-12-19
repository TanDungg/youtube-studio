const elNotSuno = document.getElementById("notSunoBanner");
const elMain = document.getElementById("mainContent");
const elTrackList = document.getElementById("trackList");
const elFolder = document.getElementById("folderInput");
const elNumbering = document.getElementById("chkNumbering");
const elLyrics = document.getElementById("chkLyrics");
const elSelectAll = document.getElementById("chkSelectAll");
const elSelectCount = document.getElementById("selectCountLabel");
const elSearch = document.getElementById("searchInput");
const elBtnRescan = document.getElementById("btnRescan");
const elBtnDownload = document.getElementById("btnDownloadSelected");
const elProgressBox = document.getElementById("progressBox");
const elProgressBar = document.getElementById("progressBar");
const elProgressText = document.getElementById("progressText");
const elBtnCancel = document.getElementById("btnCancel");

let currentTabId = null;
let allTracks = [];
let selectedIds = new Set();

function trackKey(t) {
  return t.id || t.audioUrl;
}

async function loadSavedPrefs() {
  const prefs = await chrome.storage.local.get(["folder", "addNumbering", "includeLyrics"]);
  if (typeof prefs.folder === "string") elFolder.value = prefs.folder;
  if (typeof prefs.addNumbering === "boolean") elNumbering.checked = prefs.addNumbering;
  if (typeof prefs.includeLyrics === "boolean") elLyrics.checked = prefs.includeLyrics;
}

function savePrefs() {
  chrome.storage.local.set({
    folder: elFolder.value.trim(),
    addNumbering: elNumbering.checked,
    includeLyrics: elLyrics.checked
  });
}

elFolder.addEventListener("change", savePrefs);
elNumbering.addEventListener("change", savePrefs);
elLyrics.addEventListener("change", savePrefs);

async function queryActiveTab() {
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  return tab || null;
}

async function scanReactState(tabId) {
  try {
    const results = await chrome.scripting.executeScript({
      target: { tabId },
      files: ["page_scanner.js"],
      world: "MAIN"
    });
    const payload = results?.[0]?.result;
    if (payload && typeof payload === "object" && Array.isArray(payload.clips)) {
      return payload;
    }
    return { clips: [], nowPlaying: null };
  } catch {
    return { clips: [], nowPlaying: null };
  }
}

async function scanTab(tabId) {
  elTrackList.innerHTML = `<div class="empty-state">Đang quét danh sách bài hát trên trang...</div>`;

  // 1. Scan Suno's fetched JSON clips + React component tree for exact audio_url + title + lyrics
  const { clips: reactTracks, nowPlaying } = await scanReactState(tabId);

  // 2. Scan DOM via content.js
  let scanRes = null;
  try {
    scanRes = await chrome.tabs.sendMessage(tabId, { type: "SCAN_PAGE" });
  } catch {
    try {
      await chrome.scripting.executeScript({
        target: { tabId },
        files: ["content.js"]
      });
      scanRes = await chrome.tabs.sendMessage(tabId, { type: "SCAN_PAGE" });
    } catch {
      scanRes = { tracks: [] };
    }
  }

  // 3. Get real audio URLs captured passively by background.js webRequest
  const obsRes = await chrome.runtime.sendMessage({ type: "GET_OBSERVED_AUDIO", tabId });
  const observedMap = obsRes?.map || {};

  const merged = new Map();

  // Prioritize React/JSON clip data (exact title, audio_url, and lyrics)
  for (const rt of reactTracks) {
    const key = trackKey(rt);
    if (!key) continue;
    merged.set(key, {
      id: rt.id,
      title: rt.title || `Suno Track (${(rt.id || "").slice(0, 8)})`,
      audioUrl: rt.audioUrl || "",
      thumbnail: rt.thumbnail || "",
      isPlaying: Boolean(nowPlaying?.id && rt.id === nowPlaying.id && nowPlaying.isPlaying),
      verified: Boolean(rt.audioUrl),
      lyrics: rt.lyrics || ""
    });
  }

  // Merge DOM tracks
  for (const t of scanRes?.tracks || []) {
    const key = trackKey(t);
    const obs = t.id ? observedMap[t.id.toLowerCase()] : null;
    if (merged.has(key)) {
      const existing = merged.get(key);
      if (t.isPlaying) existing.isPlaying = true;
      if (!existing.audioUrl && (t.audioUrl || obs?.url)) {
        existing.audioUrl = t.audioUrl || obs.url;
        existing.verified = true;
      }
      if ((!existing.title || existing.title.startsWith("Suno Track (")) && t.title) {
        existing.title = t.title;
      }
      if (!existing.thumbnail && t.thumbnail) existing.thumbnail = t.thumbnail;
      if (!existing.lyrics && t.lyrics) existing.lyrics = t.lyrics;
    } else {
      merged.set(key, {
        ...t,
        audioUrl: t.audioUrl || obs?.url || "",
        verified: Boolean(t.verified || obs?.url)
      });
    }
  }

  // Attach nowPlaying audio URL to its matching track if found in bottom player bar
  if (nowPlaying?.audioUrl) {
    if (nowPlaying.id && merged.has(nowPlaying.id)) {
      const existing = merged.get(nowPlaying.id);
      existing.audioUrl = existing.audioUrl || nowPlaying.audioUrl;
      existing.verified = true;
      existing.isPlaying = nowPlaying.isPlaying;
    } else {
      const npKey = nowPlaying.id || nowPlaying.audioUrl;
      if (!merged.has(npKey)) {
        merged.set(npKey, {
          id: nowPlaying.id,
          title: nowPlaying.title || "Bài đang phát trên Suno",
          audioUrl: nowPlaying.audioUrl,
          thumbnail: nowPlaying.id ? `https://cdn2.suno.ai/image_${nowPlaying.id}.jpeg` : "",
          isPlaying: nowPlaying.isPlaying,
          verified: true,
          lyrics: ""
        });
      }
    }
  }

  // Merge any network-observed audio streams not yet matched
  const obsEntries = Object.values(observedMap).sort((a, b) => (b.ts || 0) - (a.ts || 0));
  for (const entry of obsEntries) {
    // Check if this exact URL is already assigned to a track
    let alreadyHasUrl = false;
    for (const item of merged.values()) {
      if (item.audioUrl === entry.url) {
        alreadyHasUrl = true;
        break;
      }
    }
    if (alreadyHasUrl) continue;

    if (entry.id && merged.has(entry.id)) {
      const existing = merged.get(entry.id);
      if (!existing.audioUrl) {
        existing.audioUrl = entry.url;
        existing.verified = true;
      }
      continue;
    }

    // If it's the most recent audio stream without UUID and matches nowPlaying title, label it nicely
    const fallbackTitle =
      nowPlaying?.title && entry === obsEntries[0]
        ? `${nowPlaying.title} (Đang phát)`
        : entry.id
          ? `Suno Audio (${entry.id.slice(0, 8)})`
          : "Bài vừa phát trên Suno";

    merged.set(entry.id || entry.url, {
      id: entry.id,
      title: fallbackTitle,
      audioUrl: entry.url,
      thumbnail: entry.id ? `https://cdn2.suno.ai/image_${entry.id}.jpeg` : "",
      isPlaying: Boolean(nowPlaying?.isPlaying && entry === obsEntries[0]),
      verified: true,
      lyrics: ""
    });
  }

  allTracks = Array.from(merged.values());
  allTracks.sort((a, b) => Number(b.isPlaying) - Number(a.isPlaying) || Number(b.verified) - Number(a.verified));

  const validKeys = new Set(allTracks.map(trackKey));
  selectedIds = new Set([...selectedIds].filter((k) => validKeys.has(k)));

  renderTracks();
}

function getFilteredTracks() {
  const q = elSearch.value.trim().toLowerCase();
  if (!q) return allTracks;
  return allTracks.filter(
    (t) =>
      (t.title || "").toLowerCase().includes(q) ||
      (t.id || "").toLowerCase().includes(q)
  );
}

function updateSelectionUI() {
  const visible = getFilteredTracks();
  const visibleSelected = visible.filter((t) => selectedIds.has(trackKey(t))).length;

  elSelectAll.checked = visible.length > 0 && visibleSelected === visible.length;
  elSelectAll.indeterminate = visibleSelected > 0 && visibleSelected < visible.length;
  elSelectCount.textContent = `Chọn tất cả (${selectedIds.size}/${allTracks.length})`;

  elBtnDownload.disabled = selectedIds.size === 0;
  elBtnDownload.textContent =
    selectedIds.size > 0
      ? `Tải ${selectedIds.size} bài đã chọn`
      : "Chọn bài hát để tải";
}

function renderTracks() {
  const visible = getFilteredTracks();
  elTrackList.innerHTML = "";

  if (visible.length === 0) {
    elTrackList.innerHTML = `
      <div class="empty-state">
        Chưa tìm thấy bài hát nào trên màn hình.<br />
        Hãy mở mục <strong>Library / Create / Playlist</strong> trên Suno (hoặc bấm nghe thử 1 giây) rồi nhấn <strong>↻ Quét lại</strong>.
      </div>`;
    updateSelectionUI();
    return;
  }

  for (const track of visible) {
    const key = trackKey(track);
    const row = document.createElement("div");
    row.className = "track-item";

    const chk = document.createElement("input");
    chk.type = "checkbox";
    chk.checked = selectedIds.has(key);
    chk.style.accentColor = "#8b5cf6";
    chk.style.cursor = "pointer";
    chk.addEventListener("change", () => {
      if (chk.checked) selectedIds.add(key);
      else selectedIds.delete(key);
      updateSelectionUI();
    });

    const img = document.createElement("img");
    img.className = "track-thumb";
    img.src = track.thumbnail || "icons/icon48.png";
    img.onerror = () => {
      img.src = "icons/icon48.png";
    };

    const info = document.createElement("div");
    info.className = "track-info";

    const titleEl = document.createElement("div");
    titleEl.className = "track-title";
    titleEl.textContent = track.title;
    titleEl.title = track.title;

    const metaEl = document.createElement("div");
    metaEl.className = "track-meta";

    if (track.isPlaying) {
      const b = document.createElement("span");
      b.className = "badge badge-playing";
      b.textContent = "Đang phát";
      metaEl.appendChild(b);
    } else if (track.verified) {
      const b = document.createElement("span");
      b.className = "badge badge-ready";
      b.textContent = "MP3 sẵn sàng";
      metaEl.appendChild(b);
    } else {
      const b = document.createElement("span");
      b.className = "badge badge-warn";
      b.textContent = "Chưa bắt link (bấm Play)";
      metaEl.appendChild(b);
    }

    if (track.lyrics) {
      const b = document.createElement("span");
      b.className = "badge badge-lyric";
      b.textContent = "Có Lyrics";
      metaEl.appendChild(b);
    }

    const idSpan = document.createElement("span");
    idSpan.textContent = track.id ? track.id.slice(0, 8) : "audio";
    metaEl.appendChild(idSpan);

    info.appendChild(titleEl);
    info.appendChild(metaEl);

    const btnOne = document.createElement("button");
    btnOne.className = "btn-one";
    btnOne.textContent = "⬇ Tải";
    btnOne.title = `Tải nhanh "${track.title}"`;
    btnOne.addEventListener("click", () => startDownload([track], false));

    row.appendChild(chk);
    row.appendChild(img);
    row.appendChild(info);
    row.appendChild(btnOne);

    elTrackList.appendChild(row);
  }

  updateSelectionUI();
}

async function startDownload(tracksToDownload, useNumbering) {
  if (!tracksToDownload.length) return;
  savePrefs();

  elProgressBox.classList.remove("hidden");
  elBtnCancel.classList.remove("hidden");
  elProgressBar.style.width = "5%";
  elProgressText.textContent = `Đang kiểm tra & tải ${tracksToDownload.length} bài...`;
  elBtnDownload.disabled = true;

  const res = await chrome.runtime.sendMessage({
    type: "DOWNLOAD_BATCH",
    payload: {
      tracks: tracksToDownload,
      folder: elFolder.value.trim(),
      addNumbering: useNumbering,
      includeLyrics: elLyrics.checked,
      tabId: currentTabId
    }
  });

  if (res && !res.ok) {
    elProgressText.textContent = res.error || "Không thể bắt đầu tải.";
    elBtnCancel.classList.add("hidden");
    updateSelectionUI();
  }
}

chrome.runtime.onMessage.addListener((msg) => {
  if (msg.type !== "DOWNLOAD_PROGRESS") return;
  elProgressBox.classList.remove("hidden");
  const pct = msg.total > 0 ? Math.round((msg.current / msg.total) * 100) : 0;
  elProgressBar.style.width = `${pct}%`;
  elProgressText.textContent = msg.message || "";

  if (msg.status === "done" || msg.status === "cancelled") {
    elBtnCancel.classList.add("hidden");
    updateSelectionUI();
  } else {
    elBtnCancel.classList.remove("hidden");
  }
});

elSelectAll.addEventListener("change", () => {
  const visible = getFilteredTracks();
  if (elSelectAll.checked) {
    visible.forEach((t) => selectedIds.add(trackKey(t)));
  } else {
    visible.forEach((t) => selectedIds.delete(trackKey(t)));
  }
  renderTracks();
});

elSearch.addEventListener("input", renderTracks);

elBtnRescan.addEventListener("click", () => {
  if (currentTabId) scanTab(currentTabId);
});

elBtnDownload.addEventListener("click", () => {
  const chosen = allTracks.filter((t) => selectedIds.has(trackKey(t)));
  startDownload(chosen, elNumbering.checked);
});

elBtnCancel.addEventListener("click", () => {
  chrome.runtime.sendMessage({ type: "CANCEL_DOWNLOAD" });
  elProgressText.textContent = "Đang dừng...";
});

(async function init() {
  await loadSavedPrefs();
  const tab = await queryActiveTab();
  if (!tab || !/^https:\/\/([a-z0-9-]+\.)?suno\.com\//i.test(tab.url || "")) {
    elNotSuno.classList.remove("hidden");
    elMain.classList.add("hidden");
    elBtnRescan.classList.add("hidden");
    return;
  }

  currentTabId = tab.id;
  await scanTab(currentTabId);
})();
