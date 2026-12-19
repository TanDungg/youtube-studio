// Runs in MAIN world at document_start to passively collect clip metadata
// (id, title, audio_url, image_url, lyrics) from fetch / XHR / Next.js flight payloads.
(() => {
  if (window.__SUNO_DL_HOOKED__) return;
  window.__SUNO_DL_HOOKED__ = true;

  const UUID_REGEX = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
  const clipStore = (window.__SUNO_DL_CLIPS__ = window.__SUNO_DL_CLIPS__ || {});

  function saveClip(id, audioUrl, title, thumbnail, lyrics) {
    if (!id || !UUID_REGEX.test(id) || !audioUrl || !audioUrl.startsWith("http")) return;
    const key = id.toLowerCase();
    const prev = clipStore[key] || {};
    clipStore[key] = {
      id: key,
      title: (title || prev.title || "").trim(),
      audioUrl,
      thumbnail: thumbnail || prev.thumbnail || "",
      lyrics: lyrics || prev.lyrics || "",
      verified: true
    };
  }

  function collectFromData(node, depth = 0) {
    if (!node || typeof node !== "object" || depth > 7) return;

    if (Array.isArray(node)) {
      for (let i = 0; i < node.length; i++) {
        collectFromData(node[i], depth + 1);
      }
      return;
    }

    if (typeof node.id === "string" && UUID_REGEX.test(node.id)) {
      const audioUrl =
        typeof node.audio_url === "string" && node.audio_url.startsWith("http")
          ? node.audio_url
          : typeof node.audioUrl === "string" && node.audioUrl.startsWith("http")
            ? node.audioUrl
            : "";

      if (audioUrl) {
        saveClip(
          node.id,
          audioUrl,
          node.title,
          node.image_url || node.image_large_url,
          node.metadata?.prompt || node.prompt
        );
      }
    }

    const keys = Object.keys(node);
    for (let i = 0; i < keys.length; i++) {
      const val = node[keys[i]];
      if (val && typeof val === "object") {
        collectFromData(val, depth + 1);
      }
    }
  }

  function collectFromText(text) {
    if (!text || typeof text !== "string" || !text.includes("audio_url")) return;
    const unescaped = text.replace(/\\"/g, '"').replace(/\\\//g, "/");
    // Match audio_url and extract UUID from the URL or nearby id
    const audioRe = /"audio_url"\s*:\s*"(https?:\/\/[^"]+)"/g;
    let m;
    while ((m = audioRe.exec(unescaped)) !== null) {
      const url = m[1];
      const urlUuid = url.match(/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}/i);
      if (urlUuid) {
        saveClip(urlUuid[0], url);
      } else {
        // Look backwards up to 400 chars for nearest "id":"<uuid>"
        const snippet = unescaped.slice(Math.max(0, m.index - 400), m.index + 200);
        const idMatch = snippet.match(/"id"\s*:\s*"([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})"/i);
        const titleMatch = snippet.match(/"title"\s*:\s*"([^"]{1,140})"/);
        if (idMatch) {
          saveClip(idMatch[1], url, titleMatch ? titleMatch[1] : "");
        }
      }
    }
  }

  const origFetch = window.fetch;
  if (typeof origFetch === "function") {
    window.fetch = function (...args) {
      const promise = origFetch.apply(this, args);
      promise
        .then((response) => {
          try {
            const ct = (response.headers?.get("content-type") || "").toLowerCase();
            if (ct.includes("application/json")) {
              response
                .clone()
                .json()
                .then((data) => collectFromData(data, 0))
                .catch(() => {});
            } else if (ct.includes("text/") || ct.includes("x-component")) {
              response
                .clone()
                .text()
                .then((txt) => collectFromText(txt))
                .catch(() => {});
            }
          } catch {
            // Never interfere with Suno's own requests
          }
        })
        .catch(() => {});
      return promise;
    };
  }

  const origSend = XMLHttpRequest.prototype.send;
  XMLHttpRequest.prototype.send = function (...args) {
    this.addEventListener("load", () => {
      try {
        if (typeof this.responseText === "string" && this.responseText.includes("audio_url")) {
          try {
            collectFromData(JSON.parse(this.responseText), 0);
          } catch {
            collectFromText(this.responseText);
          }
        }
      } catch {
        // Ignore
      }
    });
    return origSend.apply(this, args);
  };
})();
