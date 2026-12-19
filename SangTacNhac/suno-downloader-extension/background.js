const UUID_REGEX = /[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}/i;
const AUDIO_EXT_REGEX = /\.(mp3|wav|m4a|aac|ogg|flac)(\?|$)/i;

let cancelRequested = false;
let isDownloading = false;

const sunoTabs = new Set();

function updateSunoTab(tabId, url) {
  if (tabId < 0) return;
  if (/^https:\/\/([a-z0-9-]+\.)?suno\.com\//i.test(url || "")) {
    sunoTabs.add(tabId);
  } else {
    sunoTabs.delete(tabId);
  }
}

chrome.tabs.query({}, (tabs) => {
  for (const t of tabs || []) updateSunoTab(t.id, t.url);
});

chrome.tabs.onUpdated.addListener((tabId, changeInfo, tab) => {
  if (changeInfo.url || tab?.url) {
    updateSunoTab(tabId, changeInfo.url || tab.url);
  }
});

chrome.tabs.onRemoved.addListener((tabId) => {
  sunoTabs.delete(tabId);
  chrome.storage.session.remove(`audio_tab_${tabId}`).catch(() => {});
});

// Capture REAL verified audio URLs via response Content-Type across any CDN domain
chrome.webRequest.onHeadersReceived.addListener(
  (details) => {
    if (details.tabId < 0) return;
    if (!sunoTabs.has(details.tabId)) {
      const init = details.initiator || details.documentUrl || "";
      if (!/suno\.com/i.test(init)) return;
      sunoTabs.add(details.tabId);
    }

    if (details.statusCode < 200 || details.statusCode >= 300) return;

    const ctHeader = (details.responseHeaders || []).find(
      (h) => (h.name || "").toLowerCase() === "content-type"
    );
    const ct = (ctHeader?.value || "").toLowerCase();
    const url = details.url || "";

    const isAudioMime =
      ct.startsWith("audio/") ||
      ct.includes("video/mp4") ||
      (ct.includes("octet-stream") && AUDIO_EXT_REGEX.test(url));

    if (!isAudioMime) return;

    const match = url.match(UUID_REGEX);
    const id = match ? match[0].toLowerCase() : null;
    storeObservedAudio(details.tabId, { id, url, contentType: ct, ts: Date.now() });
  },
  {
    urls: ["https://*/*"],
    types: ["media", "xmlhttprequest", "other"]
  },
  ["responseHeaders"]
);

async function storeObservedAudio(tabId, entry) {
  try {
    const key = `audio_tab_${tabId}`;
    const data = await chrome.storage.session.get(key);
    const map = data[key] || {};
    const mapKey = entry.id || entry.url;
    map[mapKey] = entry;

    const keys = Object.keys(map);
    if (keys.length > 200) {
      keys
        .sort((a, b) => (map[a].ts || 0) - (map[b].ts || 0))
        .slice(0, keys.length - 200)
        .forEach((k) => delete map[k]);
    }

    await chrome.storage.session.set({ [key]: map });
  } catch {
    // Ignore transient storage errors
  }
}

function sanitizeFilename(name, fallback = "suno_track") {
  if (!name || typeof name !== "string") return fallback;
  const cleaned = name
    .replace(/[<>:"/\\|?*\x00-\x1F]/g, " ")
    .replace(/\s+/g, " ")
    .trim()
    .replace(/^\.+|\.+$/g, "");
  return (cleaned || fallback).slice(0, 120);
}

function sanitizeFolder(folder) {
  if (!folder || typeof folder !== "string") return "";
  return folder
    .split(/[\\/]+/)
    .map((seg) => sanitizeFilename(seg, ""))
    .filter(Boolean)
    .join("/");
}

function detectFormatFromBytes(bytes, ct, url) {
  if (bytes && bytes.length >= 12) {
    // Reject XML/HTML error bodies immediately
    const headAscii = String.fromCharCode(...bytes.slice(0, 16)).trim().toLowerCase();
    if (headAscii.startsWith("<?xml") || headAscii.startsWith("<error") || headAscii.startsWith("<!doc") || headAscii.startsWith("<html") || headAscii.startsWith("{")) {
      return null;
    }
    // MP3: "ID3" or MPEG frame sync 0xFF 0xE0..0xFF
    if (
      (bytes[0] === 0x49 && bytes[1] === 0x44 && bytes[2] === 0x33) ||
      (bytes[0] === 0xff && (bytes[1] & 0xe0) === 0xe0)
    ) {
      return "mp3";
    }
    // M4A/MP4: "ftyp" at offset 4
    if (bytes[4] === 0x66 && bytes[5] === 0x74 && bytes[6] === 0x79 && bytes[7] === 0x70) {
      return "m4a";
    }
    // WAV: "RIFF" ... "WAVE"
    if (bytes[0] === 0x52 && bytes[1] === 0x49 && bytes[2] === 0x46 && bytes[3] === 0x46) {
      return "wav";
    }
    // OGG: "OggS"
    if (bytes[0] === 0x4f && bytes[1] === 0x67 && bytes[2] === 0x67 && bytes[3] === 0x53) {
      return "ogg";
    }
    // FLAC: "fLaC"
    if (bytes[0] === 0x66 && bytes[1] === 0x4c && bytes[2] === 0x61 && bytes[3] === 0x43) {
      return "flac";
    }
  }

  const lower = (ct || "").toLowerCase();
  if (lower.includes("xml") || lower.includes("html") || lower.includes("json") || lower.includes("text/")) {
    return null;
  }
  if (lower.includes("wav")) return "wav";
  if (lower.includes("mp4") || lower.includes("m4a") || lower.includes("aac")) return "m4a";
  if (lower.includes("ogg")) return "ogg";
  if (lower.includes("flac")) return "flac";
  if (lower.includes("mpeg") || lower.includes("mp3") || lower.startsWith("audio/")) return "mp3";
  if (lower.includes("octet-stream")) {
    const m = (url || "").match(/\.(wav|m4a|mp3|ogg|flac)(\?|$)/i);
    return m ? m[1].toLowerCase() : "mp3";
  }
  return null;
}

async function verifyAudioUrl(url) {
  for (const cred of ["omit", "include"]) {
    try {
      const resp = await fetch(url, {
        method: "GET",
        headers: { Range: "bytes=0-63" },
        credentials: cred
      });
      if (!resp.ok && resp.status !== 206) {
        if (resp.status === 401 || resp.status === 403) continue;
        return { ok: false, reason: `HTTP ${resp.status}` };
      }
      const ct = resp.headers.get("content-type") || "";
      const buf = new Uint8Array(await resp.arrayBuffer());
      const ext = detectFormatFromBytes(buf, ct, resp.url || url);
      if (ext) {
        return { ok: true, url: resp.url || url, ext };
      }
      return { ok: false, reason: `Không phải audio (${ct || "unknown"})` };
    } catch (e) {
      if (cred === "include") return { ok: false, reason: e.message };
    }
  }
  return { ok: false, reason: "403/404" };
}

// Fetch the official song page on suno.com to read og:audio / audio_url from HTML
async function extractAudioUrlsFromSongPage(id) {
  const found = [];
  if (!id) return found;
  try {
    const resp = await fetch(`https://suno.com/song/${id}`, {
      method: "GET",
      credentials: "include"
    });
    if (!resp.ok) return found;
    const html = await resp.text();
    const unescaped = html.replace(/\\"/g, '"').replace(/\\\//g, "/");

    // 1. OpenGraph og:audio meta tags
    const ogRe = /<meta[^>]+(?:property|name)=["']og:audio(?::secure_url)?["'][^>]+content=["']([^"']+)["']/gi;
    let m;
    while ((m = ogRe.exec(html)) !== null) {
      if (m[1].startsWith("http")) found.push(m[1]);
    }
    const ogRe2 = /<meta[^>]+content=["']([^"']+)["'][^>]+(?:property|name)=["']og:audio(?::secure_url)?["']/gi;
    while ((m = ogRe2.exec(html)) !== null) {
      if (m[1].startsWith("http")) found.push(m[1]);
    }

    // 2. Embedded JSON "audio_url":"..."
    const jsonRe = /"audio_url"\s*:\s*"(https?:\/\/[^"]+)"/g;
    while ((m = jsonRe.exec(unescaped)) !== null) {
      if (m[1].includes(id) || found.length === 0) found.push(m[1]);
    }

    // 3. Direct suno CDN audio URL matching this song ID
    const cdnRe = new RegExp(`https?:\\/\\/[a-z0-9.-]*suno\\.(?:ai|com)\\/[^"'\\s<>\\\\]*${id}[^"'\\s<>\\\\]*\\.(?:mp3|m4a|wav)(?:\\?[^"'\\s<>\\\\]*)?`, "gi");
    while ((m = cdnRe.exec(unescaped)) !== null) {
      found.push(m[0]);
    }
  } catch {
    // Ignore
  }
  return [...new Set(found)];
}

async function resolveAudioUrl(track, observedMap) {
  const candidates = [];
  if (track.audioUrl) candidates.push(track.audioUrl);
  if (track.id && observedMap && observedMap[track.id.toLowerCase()]?.url) {
    candidates.push(observedMap[track.id.toLowerCase()].url);
  }

  // Try extracting official audio_url directly from https://suno.com/song/<id>
  if (track.id && candidates.length === 0) {
    const pageUrls = await extractAudioUrlsFromSongPage(track.id);
    candidates.push(...pageUrls);
  }

  // Known Suno CDN patterns (both .ai and .com, both .mp3 and .m4a)
  if (track.id) {
    candidates.push(`https://cdn1.suno.ai/${track.id}.mp3`);
    candidates.push(`https://cdn1.suno.com/${track.id}.mp3`);
    candidates.push(`https://cdn2.suno.ai/${track.id}.mp3`);
    candidates.push(`https://cdn2.suno.com/${track.id}.mp3`);
    candidates.push(`https://cdn1.suno.ai/${track.id}.m4a`);
    candidates.push(`https://cdn1.suno.com/${track.id}.m4a`);
    candidates.push(`https://audiopipe.suno.ai/?item_id=${track.id}`);
  }

  const unique = [...new Set(candidates.filter(Boolean))];
  const errors = [];
  for (const url of unique) {
    const check = await verifyAudioUrl(url);
    if (check.ok) {
      return { ok: true, url: check.url, ext: check.ext };
    }
    errors.push(`${new URL(url).hostname}: ${check.reason}`);
  }

  return { ok: false, detail: errors.slice(0, 2).join("; ") || "Không tìm thấy link audio" };
}

function downloadWithChrome(url, filename) {
  return new Promise((resolve, reject) => {
    chrome.downloads.download(
      {
        url,
        filename,
        conflictAction: "uniquify",
        saveAs: false
      },
      (downloadId) => {
        if (chrome.runtime.lastError || !downloadId) {
          reject(new Error(chrome.runtime.lastError?.message || "Không thể bắt đầu tải file"));
        } else {
          resolve(downloadId);
        }
      }
    );
  });
}

function delay(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

function notifyPopup(payload) {
  chrome.runtime.sendMessage(payload).catch(() => {});
}

async function handleBatchDownload({ tracks, folder, addNumbering, includeLyrics, tabId }) {
  if (isDownloading) {
    return { ok: false, error: "Đang có tiến trình tải khác chạy." };
  }

  isDownloading = true;
  cancelRequested = false;

  const cleanFolder = sanitizeFolder(folder);
  const key = `audio_tab_${tabId}`;
  const stored = tabId ? await chrome.storage.session.get(key) : {};
  const observedMap = stored[key] || {};

  let successCount = 0;
  let failCount = 0;
  let lastError = "";
  const total = tracks.length;

  try {
    for (let i = 0; i < total; i++) {
      if (cancelRequested) {
        notifyPopup({
          type: "DOWNLOAD_PROGRESS",
          status: "cancelled",
          current: i,
          total,
          successCount,
          failCount,
          message: `Đã hủy. Hoàn thành ${successCount}/${total} bài.`
        });
        break;
      }

      const track = tracks[i];
      const indexPrefix = addNumbering ? `${String(i + 1).padStart(2, "0")} - ` : "";
      const baseName = `${indexPrefix}${sanitizeFilename(track.title, `suno_${track.id?.slice(0, 8) || i + 1}`)}`;

      notifyPopup({
        type: "DOWNLOAD_PROGRESS",
        status: "running",
        current: i + 1,
        total,
        successCount,
        failCount,
        message: `Đang tìm link & tải (${i + 1}/${total}): ${track.title}`
      });

      try {
        const resolved = await resolveAudioUrl(track, observedMap);
        if (!resolved.ok) {
          throw new Error(resolved.detail);
        }

        const audioPath = cleanFolder ? `${cleanFolder}/${baseName}.${resolved.ext}` : `${baseName}.${resolved.ext}`;
        await downloadWithChrome(resolved.url, audioPath);

        if (includeLyrics && track.lyrics && track.lyrics.trim()) {
          const lyricDataUrl =
            "data:text/plain;charset=utf-8," + encodeURIComponent(track.lyrics.trim());
          const lyricPath = cleanFolder ? `${cleanFolder}/${baseName}.txt` : `${baseName}.txt`;
          await downloadWithChrome(lyricDataUrl, lyricPath);
        }

        successCount++;
      } catch (err) {
        failCount++;
        lastError = err.message;
        notifyPopup({
          type: "DOWNLOAD_PROGRESS",
          status: "running",
          current: i + 1,
          total,
          successCount,
          failCount,
          message: `Lỗi "${track.title}": ${err.message}`
        });
      }

      if (i < total - 1 && !cancelRequested) {
        await delay(1400);
      }
    }

    if (!cancelRequested) {
      notifyPopup({
        type: "DOWNLOAD_PROGRESS",
        status: "done",
        current: total,
        total,
        successCount,
        failCount,
        message:
          failCount === 0
            ? `Hoàn tất! Đã tải thành công ${successCount}/${total} bài.`
            : `Xong: ${successCount} thành công, ${failCount} lỗi (${lastError}).`
      });
    }
  } finally {
    isDownloading = false;
    cancelRequested = false;
  }

  return { ok: true, successCount, failCount };
}

chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {
  if (msg.type === "GET_OBSERVED_AUDIO") {
    const key = `audio_tab_${msg.tabId}`;
    chrome.storage.session
      .get(key)
      .then((res) => sendResponse({ ok: true, map: res[key] || {} }))
      .catch(() => sendResponse({ ok: true, map: {} }));
    return true;
  }

  if (msg.type === "DOWNLOAD_BATCH") {
    handleBatchDownload(msg.payload)
      .then((res) => sendResponse(res))
      .catch((err) => sendResponse({ ok: false, error: err.message }));
    return true;
  }

  if (msg.type === "CANCEL_DOWNLOAD") {
    cancelRequested = true;
    sendResponse({ ok: true });
    return false;
  }

  if (msg.type === "GET_DOWNLOAD_STATE") {
    sendResponse({ isDownloading });
    return false;
  }
});
