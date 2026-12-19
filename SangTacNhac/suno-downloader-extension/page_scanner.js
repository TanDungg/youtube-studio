// Runs in MAIN world when popup opens: returns clips from hook_main.js,
// Next.js inline flight payloads (__next_f), React fibers, and bottom player bar.
(() => {
  const UUID_REGEX = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
  const clips = new Map();
  const visited = new WeakSet();

  function upsert(id, audioUrl, title, thumbnail, lyrics) {
    if (!id || !UUID_REGEX.test(id) || !audioUrl || !audioUrl.startsWith("http")) return;
    const key = id.toLowerCase();
    const existing = clips.get(key) || {};
    clips.set(key, {
      id: key,
      title: (title || existing.title || "").trim(),
      audioUrl,
      thumbnail: thumbnail || existing.thumbnail || "",
      lyrics: lyrics || existing.lyrics || "",
      verified: true
    });
  }

  // 1. Grab everything already collected by hook_main.js
  const hooked = window.__SUNO_DL_CLIPS__ || {};
  for (const [id, item] of Object.entries(hooked)) {
    if (item && item.audioUrl) {
      upsert(id, item.audioUrl, item.title, item.thumbnail, item.lyrics);
    }
  }

  // 2. Scan Next.js App Router flight payloads (self.__next_f) & inline scripts
  function scanRawText(raw) {
    if (!raw || typeof raw !== "string" || !raw.includes("audio_url")) return;
    const unescaped = raw.replace(/\\"/g, '"').replace(/\\\//g, "/");
    const audioRe = /"audio_url"\s*:\s*"(https?:\/\/[^"]+)"/g;
    let m;
    while ((m = audioRe.exec(unescaped)) !== null) {
      const url = m[1];
      const urlUuid = url.match(/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}/i);
      const snippet = unescaped.slice(Math.max(0, m.index - 400), m.index + 250);
      const idMatch = snippet.match(/"id"\s*:\s*"([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})"/i);
      const titleMatch = snippet.match(/"title"\s*:\s*"([^"]{1,140})"/);
      const id = (urlUuid && urlUuid[0]) || (idMatch && idMatch[1]);
      if (id) upsert(id, url, titleMatch ? titleMatch[1] : "");
    }
  }

  if (Array.isArray(window.__next_f)) {
    for (const chunk of window.__next_f) {
      if (Array.isArray(chunk)) {
        for (const part of chunk) {
          if (typeof part === "string") scanRawText(part);
        }
      }
    }
  }
  for (const script of document.querySelectorAll("script:not([src])")) {
    if (script.textContent && script.textContent.includes("audio_url")) {
      scanRawText(script.textContent);
    }
  }

  // 3. Scan React props/fibers on visible song rows
  function maybeRecordClip(obj) {
    if (!obj || typeof obj !== "object") return;
    if (typeof obj.id === "string" && UUID_REGEX.test(obj.id)) {
      const audioUrl =
        typeof obj.audio_url === "string" && obj.audio_url.startsWith("http")
          ? obj.audio_url
          : typeof obj.audioUrl === "string" && obj.audioUrl.startsWith("http")
            ? obj.audioUrl
            : "";
      if (audioUrl) {
        upsert(
          obj.id,
          audioUrl,
          obj.title,
          obj.image_url || obj.image_large_url,
          obj.metadata?.prompt || obj.prompt
        );
      }
    }
  }

  function walkObject(obj, depth = 0) {
    if (!obj || typeof obj !== "object" || depth > 7) return;
    if (visited.has(obj)) return;
    visited.add(obj);

    maybeRecordClip(obj);

    if (Array.isArray(obj)) {
      const max = Math.min(obj.length, 80);
      for (let i = 0; i < max; i++) walkObject(obj[i], depth + 1);
      return;
    }

    const keys = Object.keys(obj);
    for (let i = 0; i < keys.length && i < 60; i++) {
      const k = keys[i];
      if (k === "children" || k === "ownerDocument" || k === "window" || k === "stateNode") continue;
      const val = obj[k];
      if (val && typeof val === "object") walkObject(val, depth + 1);
    }
  }

  const targets = document.querySelectorAll('a[href*="/song/"], [role="row"], article, li, audio');
  const limit = Math.min(targets.length, 250);
  for (let i = 0; i < limit; i++) {
    const el = targets[i];
    const reactKeys = Object.keys(el).filter(
      (k) => k.startsWith("__reactProps$") || k.startsWith("__reactFiber$")
    );
    for (const rk of reactKeys) {
      let node = el[rk];
      if (rk.startsWith("__reactProps$")) {
        walkObject(node, 0);
      } else {
        let hops = 0;
        while (node && hops < 12) {
          if (node.memoizedProps) walkObject(node.memoizedProps, 0);
          if (node.memoizedState) walkObject(node.memoizedState, 1);
          node = node.return;
          hops++;
        }
      }
    }
  }

  // 4. Detect currently playing song info from bottom player bar if present
  let nowPlaying = null;
  const audioEl = Array.from(document.querySelectorAll("audio")).find(
    (a) => a.currentSrc || a.src
  );
  if (audioEl) {
    const audioSrc = audioEl.currentSrc || audioEl.src;
    const links = Array.from(document.querySelectorAll('a[href*="/song/"]'));
    let bottomLink = null;
    let maxTop = -1;
    for (const lnk of links) {
      const rect = lnk.getBoundingClientRect();
      if (rect.height > 0 && rect.top > window.innerHeight * 0.72 && rect.top > maxTop) {
        maxTop = rect.top;
        bottomLink = lnk;
      }
    }
    const hrefMatch = bottomLink?.getAttribute("href")?.match(/\/song\/([0-9a-f-]{36})/i);
    nowPlaying = {
      id: hrefMatch ? hrefMatch[1].toLowerCase() : null,
      title: (bottomLink?.textContent || "").trim(),
      audioUrl: audioSrc && audioSrc.startsWith("http") ? audioSrc : "",
      isPlaying: !audioEl.paused
    };
  }

  return {
    clips: Array.from(clips.values()),
    nowPlaying
  };
})();
