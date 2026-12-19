(() => {
  const UUID_REGEX = /[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}/i;
  const DURATION_REGEX = /^\d{1,2}:\d{2}$/;
  const NOISE_TEXT_REGEX = /^(v\d+(\.\d+)?|play|pause|like|share|public|private|remix|cover|extend|download|audio|instrumental|create|upgrade|\d+\s*(k|m|views|plays|likes)?)$/i;

  function cleanText(str) {
    return (str || "").replace(/\s+/g, " ").trim();
  }

  function isUsefulTitle(text) {
    const t = cleanText(text);
    if (!t || t.length < 2 || t.length > 140) return false;
    if (DURATION_REGEX.test(t)) return false;
    if (NOISE_TEXT_REGEX.test(t)) return false;
    if (/^https?:\/\//i.test(t)) return false;
    return true;
  }

  function extractTitleNearElement(el, id) {
    // 1. Direct text / aria-label / title of link
    const directCandidates = [
      el.getAttribute?.("title"),
      el.getAttribute?.("aria-label"),
      el.textContent
    ];
    for (const c of directCandidates) {
      if (isUsefulTitle(c)) return cleanText(c);
    }

    // 2. Search inside nearest card/row container
    const container =
      el.closest('[data-testid*="clip"], [data-testid*="song"], [role="row"], article, li') ||
      el.parentElement?.parentElement;

    if (container) {
      // Prefer headings or song links with text
      const selectors = [
        `a[href*="/song/${id}"]`,
        "h1, h2, h3, h4",
        '[class*="title"]',
        "span, p"
      ];
      for (const sel of selectors) {
        const nodes = container.querySelectorAll(sel);
        for (const node of nodes) {
          if (node.children.length > 2) continue;
          const t = cleanText(node.textContent);
          if (isUsefulTitle(t)) return t;
        }
      }
    }

    return "";
  }

  function extractThumbnailNearElement(el, id) {
    const container =
      el.closest('[data-testid*="clip"], [data-testid*="song"], [role="row"], article, li') ||
      el.parentElement?.parentElement;
    if (container) {
      const img = container.querySelector("img[src]");
      if (img?.src) return img.src;
    }
    return id ? `https://cdn2.suno.ai/image_${id}.jpeg` : "";
  }

  function extractVisibleLyrics() {
    // Check text blocks that look like song lyrics (multi-line or contain [Verse]/[Chorus])
    const candidates = document.querySelectorAll(
      'textarea, pre, [class*="lyric"], [class*="whitespace-pre"], p, div'
    );
    let bestLyrics = "";
    for (const el of candidates) {
      if (el.children.length > 3) continue;
      const raw = (el.tagName === "TEXTAREA" ? el.value : el.innerText || "").trim();
      if (raw.length < 40 || raw.length > 15000) continue;

      const lines = raw.split(/\r?\n/).filter((l) => l.trim().length > 0);
      const hasSectionTag = /\[(intro|verse|chorus|bridge|outro|pre-chorus|hook|instrumental)/i.test(raw);

      if ((hasSectionTag && lines.length >= 4) || lines.length >= 8) {
        // Avoid grabbing huge page wrappers
        if (raw.length > bestLyrics.length && raw.length < 8000) {
          bestLyrics = raw;
        }
      }
    }
    return bestLyrics;
  }

  function scanPerformanceAudio() {
    const found = {};
    try {
      const entries = performance.getEntriesByType("resource") || [];
      for (const e of entries) {
        const url = e.name || "";
        if (/\.(mp3|wav|m4a)(\?|$)/i.test(url) || url.includes("audiopipe.suno.ai")) {
          const match = url.match(UUID_REGEX);
          if (match) {
            found[match[0].toLowerCase()] = url;
          }
        }
      }
    } catch {
      // Ignore
    }
    return found;
  }

  function scanPageTracks() {
    const tracksMap = new Map();
    const perfAudio = scanPerformanceAudio();
    const pageUrlMatch = window.location.href.match(/\/song\/([0-9a-f-]{36})/i);
    const currentDetailId = pageUrlMatch ? pageUrlMatch[1].toLowerCase() : null;
    const visibleLyrics = extractVisibleLyrics();

    // 1. Check active <audio> elements (currently playing or loaded in player)
    const audioEls = document.querySelectorAll("audio");
    for (const audio of audioEls) {
      const src = audio.currentSrc || audio.src || "";
      if (!src) continue;
      const match = src.match(UUID_REGEX);
      const id = match ? match[0].toLowerCase() : null;
      const key = id || src;

      if (!tracksMap.has(key)) {
        tracksMap.set(key, {
          id,
          title: "",
          audioUrl: src,
          thumbnail: id ? `https://cdn2.suno.ai/image_${id}.jpeg` : "",
          isPlaying: !audio.paused,
          verified: true,
          lyrics: id && id === currentDetailId ? visibleLyrics : ""
        });
      } else {
        const existing = tracksMap.get(key);
        existing.audioUrl = src;
        existing.verified = true;
        if (!audio.paused) existing.isPlaying = true;
      }
    }

    // 2. Scan all /song/<uuid> links in DOM order
    const songLinks = document.querySelectorAll('a[href*="/song/"]');
    for (const link of songLinks) {
      const href = link.getAttribute("href") || "";
      const match = href.match(/\/song\/([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})/i);
      if (!match) continue;

      const id = match[1].toLowerCase();
      const title = extractTitleNearElement(link, id);
      const thumb = extractThumbnailNearElement(link, id);

      if (!tracksMap.has(id)) {
        tracksMap.set(id, {
          id,
          title: title || `Suno Track (${id.slice(0, 8)})`,
          audioUrl: perfAudio[id] || "",
          thumbnail: thumb,
          isPlaying: false,
          verified: Boolean(perfAudio[id]),
          lyrics: id === currentDetailId ? visibleLyrics : ""
        });
      } else {
        const existing = tracksMap.get(id);
        if ((!existing.title || existing.title.startsWith("Suno Track (")) && title) {
          existing.title = title;
        }
        if (!existing.thumbnail && thumb) existing.thumbnail = thumb;
        if (!existing.audioUrl && perfAudio[id]) {
          existing.audioUrl = perfAudio[id];
          existing.verified = true;
        }
      }
    }

    // 3. Fallback: scan suno CDN image thumbnails in case cards don't have /song/ anchor
    const imgs = document.querySelectorAll('img[src*="suno.ai"]');
    for (const img of imgs) {
      const src = img.getAttribute("src") || "";
      const match = src.match(UUID_REGEX);
      if (!match) continue;
      const id = match[0].toLowerCase();
      if (tracksMap.has(id)) continue;

      const title = extractTitleNearElement(img, id);
      tracksMap.set(id, {
        id,
        title: title || `Suno Track (${id.slice(0, 8)})`,
        audioUrl: perfAudio[id] || "",
        thumbnail: src,
        isPlaying: false,
        verified: Boolean(perfAudio[id]),
        lyrics: id === currentDetailId ? visibleLyrics : ""
      });
    }

    // 4. If we're directly on a /song/<uuid> page, make sure that song is included at the top
    if (currentDetailId && !tracksMap.has(currentDetailId)) {
      const h1 = document.querySelector("h1");
      const pageTitle = isUsefulTitle(h1?.textContent)
        ? cleanText(h1.textContent)
        : cleanText(document.title.replace(/\s*[|\-–]\s*Suno.*$/i, "")) ||
          `Suno Track (${currentDetailId.slice(0, 8)})`;

      tracksMap.set(currentDetailId, {
        id: currentDetailId,
        title: pageTitle,
        audioUrl: perfAudio[currentDetailId] || "",
        thumbnail: `https://cdn2.suno.ai/image_${currentDetailId}.jpeg`,
        isPlaying: false,
        verified: Boolean(perfAudio[currentDetailId]),
        lyrics: visibleLyrics
      });
    }

    // Normalize fallback titles and put currently playing track first
    const list = Array.from(tracksMap.values()).map((t) => ({
      ...t,
      title: t.title || (t.id ? `Suno Track (${t.id.slice(0, 8)})` : "Suno Audio")
    }));

    list.sort((a, b) => Number(b.isPlaying) - Number(a.isPlaying));
    return {
      tracks: list,
      pageUrl: window.location.href,
      hasVisibleLyrics: Boolean(visibleLyrics)
    };
  }

  chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {
    if (msg.type === "SCAN_PAGE") {
      try {
        const result = scanPageTracks();
        sendResponse({ ok: true, ...result });
      } catch (err) {
        sendResponse({ ok: false, error: err.message, tracks: [] });
      }
      return false;
    }
  });
})();
