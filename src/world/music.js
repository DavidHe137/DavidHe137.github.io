// src/world/music.js — the record's music and the beat clock (dance track, music unit).
//
// The song (Nujabes, "World's End Rhapsody") is never hosted here: it plays through a hidden
// YouTube IFrame player (official upload, id in the beat map's audio_source.id). The dance is
// driven by a *beat clock*, a plain object computed from the precomputed beat map
// content/music/worlds_end_rhapsody.beats.json and the player's current time.
//
// Two layers:
//   1. Pure, DOM-free helpers (Node-testable, used for ?song= screenshots):
//        loadSong({ playlist, id, fallback }) -> map   (song chosen by data: playlist.json)
//        loadBeatMap(url) -> map          prepareMap(json) -> map (idempotent)
//        clockAt(map, t, { playing = true, state }) -> clock
//        beatToTime(map, beat)            timeToBeat(map, t)
//        nextBeatTime(map, t, { downbeat })   songParam(search)   musicParams(search)
//   2. createMusic({ map, container, onState, ... }) -> music: the hidden player + a smooth,
//      drift-corrected clock. music.clock(nowSeconds) returns the same clock object.
//
// Clock object (contract: docs/agent-notes/dance.md §1). Extra keys are additions only.
//   { playing, t, beat, beatPhase, bar, downbeat, energy, section, sectionName, state, map,
//     beatInBar, barPhase, phrase, phrasePhase, sectionLabel, sectionPhase, duration }
//
// ----------------------------------------------------------------------------------------
// ENGINE INTEGRATION (engine track wires this; nothing here touches three.js)
//
//   import { loadSong, createMusic, musicParams } from "./world/music.js";
//   const p = musicParams(location.search);       // { song, offset, track } from ?song= ?offset= ?track=
//   const map = await loadSong({ playlist: "/content/music/playlist.json", id: p.track });
//   const music = createMusic({
//     map,                                         // null map -> stand-in: toggle() just "skips"
//     song: p.song,                                // number|null: ?song=<s> freezes song time
//     offset: p.offset ?? undefined,               // ?offset=<s> overrides audio_source.calibration_offset_s
//     onState: (state) => recordPlayer.setState(state),   // "off"|"loading"|"playing"|...
//   });
//   // Raycast click on the record player (inside the pointer/click handler itself, so the
//   // browser counts it as a user gesture and the audio unlocks):
//   canvas.addEventListener("click", (e) => { if (hitRecordPlayer(e)) music.toggle(); });
//   // Keyboard path for accessibility: Enter/Space on the focused record-player proxy -> toggle().
//
//   // Per frame (engine's real wall clock in seconds, NOT the deterministic ?t= time):
//   const clock = music.clock(wallSeconds);
//   if (clock.playing && !dancing) { director.enterDance(clock); dancing = true; }
//   if (!clock.playing && dancing && clock.state !== "loading") { director.exitDance(); dancing = false; }
//   dance.pose(id, clock) ...                      // rats never dance to silence (playing=false)
//   recordPlayer.update(dt, t, clock)              // platter spin, tonearm, "skipping" wobble
//
//   States: off -> loading (API/video buffering) -> playing <-> paused/loading;
//   failure -> blocked (~0.6 s) -> skipping (needle bounces, no audio, playing=false) -> toggle() -> off.
//   Brief buffering mid-song keeps state "loading" with playing=false; the director may hold
//   the dance (do not exitDance on "loading") — the clock freezes and resumes without a jump.
//
//   Screenshot mode: with { song: s } (from ?song=<s>) no player is created and clock() always
//   returns clockAt(map, s) with playing=true, state "playing" — deterministic.
//   The API script loads lazily on the first user gesture anywhere on the page (pointerdown /
//   keydown), so by the time the record is clicked the player is usually ready.
// ----------------------------------------------------------------------------------------

// The song is data: content/music/playlist.json -> <song>.beats.json -> audio_source.id.
// Proposed playlist shape (owned by the dance lead):
//   { "version": 1, "default": "worlds_end_rhapsody",
//     "songs": { "worlds_end_rhapsody": { "beats": "content/music/worlds_end_rhapsody.beats.json",
//                                          "title": "World's End Rhapsody", "artist": "Nujabes" } } }
// "beats" is resolved relative to the playlist URL's site root (leading "/" optional).
const DOWNBEAT_WINDOW = 0.04; // s
const FAIL_CODES = new Set([2, 5, 100, 101, 150]);

// ======================================================================== pure helpers

/** Normalise a parsed beat-map JSON (idempotent). Adds non-enumerable caches. */
export function prepareMap(json) {
  if (json && json.__prepared) return json;
  const m = json;
  const beats = Float64Array.from(m.beats || []);
  const nb = beats.length;
  // downbeat -> beat index (nearest)
  const db = (m.downbeats || []).map((t) => nearestIndex(beats, t));
  const downIdx = Int32Array.from(db.length ? db : rangeStep(m.downbeat_phase || 0, nb, 4));
  const energy = Float64Array.from(m.energy_curve || m.beat_energy || new Array(nb).fill(0.5));
  const starts = Float64Array.from(m.section_starts || [0]);
  const names = (m.section_names || []).slice();
  const labels = (m.sections || []).map((s) => s.label || s.name);
  const phraseBeats = Int32Array.from(m.phrase_beats || rangeStep(downIdx[0] || 0, nb, 32));
  const cache = {
    beats, nb, downIdx, energy, starts, names, labels, phraseBeats,
    downTimes: Float64Array.from(downIdx, (i) => beats[i]),
    duration: m.duration || (nb ? beats[nb - 1] + 1 : 0),
    p0: nb > 1 ? beats[1] - beats[0] : 60 / (m.bpm || 120),
    pN: nb > 1 ? beats[nb - 1] - beats[nb - 2] : 60 / (m.bpm || 120),
  };
  Object.defineProperty(m, "__prepared", { value: cache, enumerable: false });
  return m;
}

/** fetch + prepare. Works in browsers and Node 18+ (fetch). */
export async function loadBeatMap(url) {
  const res = await fetch(url);
  if (!res.ok) throw new Error(`beat map ${url}: HTTP ${res.status}`);
  return prepareMap(await res.json());
}

/** Continuous beat index at song time t (extrapolated before the first / after the last beat). */
export function timeToBeat(map, t) {
  const c = prepareMap(map).__prepared;
  const b = c.beats;
  if (!c.nb) return 0;
  if (t < b[0]) return (t - b[0]) / c.p0;
  if (t >= b[c.nb - 1]) return c.nb - 1 + (t - b[c.nb - 1]) / c.pN;
  const i = upperBound(b, t) - 1; // b[i] <= t < b[i+1]
  return i + (t - b[i]) / (b[i + 1] - b[i]);
}

/** Inverse of timeToBeat: song time of a (continuous) beat index. */
export function beatToTime(map, beat) {
  const c = prepareMap(map).__prepared;
  const b = c.beats;
  if (!c.nb) return 0;
  if (beat <= 0) return b[0] + beat * c.p0;
  if (beat >= c.nb - 1) return b[c.nb - 1] + (beat - (c.nb - 1)) * c.pN;
  const i = Math.floor(beat);
  return b[i] + (beat - i) * (b[i + 1] - b[i]);
}

/** Time of the next beat (or downbeat) strictly after t; Infinity past the end. */
export function nextBeatTime(map, t, { downbeat = false } = {}) {
  const c = prepareMap(map).__prepared;
  const arr = downbeat ? c.downTimes : c.beats;
  const i = upperBound(arr, t);
  return i < arr.length ? arr[i] : Infinity;
}

/** The beat clock at song time t. Pure. */
export function clockAt(map, t, opts = {}) {
  const m = prepareMap(map);
  const c = m.__prepared;
  const playing = opts.playing ?? true;
  const state = opts.state ?? (playing ? "playing" : "off");
  const beat = timeToBeat(m, t);
  const beatPhase = beat - Math.floor(beat);

  // bars: piecewise between downbeat beat indices
  const d = c.downIdx;
  let bar;
  if (!d.length) bar = beat / 4;
  else if (beat < d[0]) bar = (beat - d[0]) / 4;
  else {
    const k = upperBound(d, beat) - 1;
    const span = k + 1 < d.length ? d[k + 1] - d[k] : 4;
    bar = k + (beat - d[k]) / span;
  }
  const barPhase = bar - Math.floor(bar);

  // downbeat window
  let downbeat = false;
  if (c.downTimes.length) {
    const j = upperBound(c.downTimes, t);
    const a = j > 0 ? Math.abs(t - c.downTimes[j - 1]) : Infinity;
    const b = j < c.downTimes.length ? Math.abs(c.downTimes[j] - t) : Infinity;
    downbeat = Math.min(a, b) <= DOWNBEAT_WINDOW;
  }

  // energy: linear interpolation of the per-beat curve, clamped at the ends
  let energy = 0;
  const e = c.energy;
  if (e.length) {
    const x = Math.min(Math.max(beat, 0), e.length - 1);
    const i = Math.floor(x);
    const f = x - i;
    energy = i + 1 < e.length ? e[i] * (1 - f) + e[i + 1] * f : e[i];
  }

  // section
  const s = Math.max(0, upperBound(c.starts, t) - 1);
  const sStart = c.starts[s];
  const sEnd = s + 1 < c.starts.length ? c.starts[s + 1] : c.duration;
  const sectionName = c.names[s] || "verse";
  const sectionLabel = c.labels[s] || sectionName;
  const sectionPhase = sEnd > sStart ? clamp01((t - sStart) / (sEnd - sStart)) : 0;

  // phrase (8-bar blocks restarted at sections)
  const pb = c.phraseBeats;
  let phrase = -1, phrasePhase = 0;
  if (pb.length && beat >= pb[0]) {
    phrase = upperBound(pb, beat) - 1;
    const next = phrase + 1 < pb.length ? pb[phrase + 1] : Math.max(c.nb, pb[phrase] + 32);
    phrasePhase = clamp01((beat - pb[phrase]) / (next - pb[phrase]));
  }

  return {
    playing, t, beat, beatPhase, bar, downbeat, energy,
    section: s, sectionName, state, map: m,
    beatInBar: Math.floor(barPhase * 4 + 1e-9), barPhase, phrase, phrasePhase,
    sectionLabel, sectionPhase, duration: c.duration,
  };
}

/** ?song=<seconds> (number) or null. Accepts a search string or URLSearchParams. */
export function songParam(search) {
  try {
    const p = typeof search === "string" ? new URLSearchParams(search) : search;
    const v = p && p.get("song");
    if (v == null || v === "") return null;
    const n = Number(v);
    return Number.isFinite(n) ? n : null;
  } catch { return null; }
}

/** { song, offset, track } from ?song=<s> ?offset=<s> ?track=<id> (numbers or null). */
export function musicParams(search) {
  let p;
  try { p = typeof search === "string" ? new URLSearchParams(search) : search; } catch { p = null; }
  const num = (k) => { const v = p && p.get(k); if (v == null || v === "") return null; const n = Number(v); return Number.isFinite(n) ? n : null; };
  return { song: num("song"), offset: num("offset"), track: (p && p.get("track")) || null };
}

/**
 * Load the beat map of a song chosen by data. Never throws: on any failure it warns and
 * tries `fallback` (a beats URL), then resolves null (createMusic(null map) is a safe stand-in).
 */
export async function loadSong({ playlist = "/content/music/playlist.json", id = null, fallback = null } = {}) {
  try {
    const res = await fetch(playlist);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const pl = await res.json();
    const key = id && pl.songs?.[id] ? id : pl.default ?? Object.keys(pl.songs || {})[0];
    if (id && key !== id) console.warn(`[music] track "${id}" not in playlist; using "${key}"`);
    const entry = pl.songs?.[key];
    if (!entry?.beats) throw new Error(`no beats for "${key}"`);
    const url = new URL(entry.beats, new URL("/", new URL(playlist, baseURL()))).href;
    const map = await loadBeatMap(url);
    Object.defineProperty(map, "songId", { value: key, enumerable: false });
    return map;
  } catch (e) {
    console.warn(`[music] playlist ${playlist}: ${e.message || e}` + (fallback ? `; falling back to ${fallback}` : ""));
    if (!fallback) return null;
    try { return await loadBeatMap(fallback); } catch (e2) { console.warn(`[music] fallback failed: ${e2.message}`); return null; }
  }
}
function baseURL() { return typeof location !== "undefined" ? location.href : "http://localhost/"; }

// ======================================================================== live player

/**
 * createMusic({ map, container, onState, song, videoId, offset, YT, apiTimeoutMs,
 *               startTimeoutMs, toast, gestureWarmup })
 *  - map: prepared beat map (required)
 *  - container: element for the hidden iframe (default document.body)
 *  - onState(state, music): called on every state change
 *  - song: number -> frozen screenshot mode (no player)
 *  - offset: seconds added to getCurrentTime() (default map.audio_source.calibration_offset_s)
 *  - YT: inject a YouTube-API-compatible namespace (tests); otherwise iframe_api is loaded lazily
 */
export function createMusic(opts = {}) {
  if (!opts.map) console.warn("[music] no beat map: record player will only skip");
  const map = prepareMap(opts.map || { beats: [], section_starts: [0], duration: 0 });
  const onState = opts.onState || (() => {});
  const videoId = opts.videoId || map.audio_source?.id || null;
  const apiTimeoutMs = opts.apiTimeoutMs ?? 6000;
  const startTimeoutMs = opts.startTimeoutMs ?? 5000;
  let offset = opts.offset ?? map.audio_source?.calibration_offset_s ?? 0;

  // ---- frozen screenshot mode
  if (opts.song != null && Number.isFinite(opts.song)) {
    const frozen = clockAt(map, opts.song, { playing: true, state: "playing" });
    return {
      get state() { return "playing"; }, frozen: true,
      play() {}, stop() {}, toggle() {}, setOffset() {}, dispose() {}, warm() {},
      clock() { return frozen; },
    };
  }

  const hasDOM = typeof document !== "undefined";
  const container = opts.container || (hasDOM ? document.body : null);
  let state = "off";
  let want = false;          // user wants music (needle down)
  let player = null, ready = false, apiPromise = null, host = null;
  let startTimer = 0, blockTimer = 0, disposed = false;
  let lastPlayerState = -1;

  // clock model: t_song = media + offset; media ≈ base + (now - nowRef) while playing
  const samples = [];        // { now, d } with d = media - now (upper envelope estimator)
  let modelOff = null;       // displayed (slewed) media - now
  let lastNow = null, lastOut = 0, lastPoll = -1, frozenMedia = 0;
  let pendingSnap = true;

  const setState = (s) => {
    if (s === state) return;
    state = s;
    try { onState(s, api); } catch (e) { console.error(e); }
  };

  // ---- YouTube API loading (lazy)
  function loadApi() {
    if (opts.YT) return Promise.resolve(opts.YT);
    if (apiPromise) return apiPromise;
    apiPromise = new Promise((resolve, reject) => {
      if (!hasDOM) return reject(new Error("no DOM"));
      const w = window;
      if (w.YT && w.YT.Player) return resolve(w.YT);
      const timer = setTimeout(() => reject(new Error("YouTube IFrame API timeout")), apiTimeoutMs);
      const prev = w.onYouTubeIframeAPIReady;
      w.onYouTubeIframeAPIReady = () => {
        clearTimeout(timer);
        try { prev && prev(); } catch {}
        resolve(w.YT);
      };
      if (!document.querySelector('script[data-music-yt]')) {
        const s = document.createElement("script");
        s.src = "https://www.youtube.com/iframe_api";
        s.async = true;
        s.dataset.musicYt = "1";
        s.onerror = () => { clearTimeout(timer); reject(new Error("YouTube IFrame API failed to load")); };
        document.head.appendChild(s);
      }
    });
    apiPromise.catch(() => { apiPromise = null; });
    return apiPromise;
  }

  function ensurePlayer() {
    if (player) return Promise.resolve(player);
    return loadApi().then((YT) => new Promise((resolve, reject) => {
      if (disposed) return reject(new Error("disposed"));
      if (hasDOM && container) {
        host = document.createElement("div");
        host.setAttribute("aria-hidden", "true");
        host.style.cssText = "position:fixed;left:-10px;top:-10px;width:1px;height:1px;" +
          "overflow:hidden;opacity:0.01;pointer-events:none;z-index:-1;";
        const slot = document.createElement("div");
        host.appendChild(slot);
        container.appendChild(host);
        var el = slot;
      }
      const timer = setTimeout(() => reject(new Error("player ready timeout")), apiTimeoutMs);
      player = new YT.Player(el || "music-yt", {
        width: 1, height: 1, videoId,
        host: opts.host || "https://www.youtube-nocookie.com",
        playerVars: { autoplay: 0, controls: 0, disablekb: 1, fs: 0, playsinline: 1, rel: 0,
          iv_load_policy: 3, modestbranding: 1, origin: hasDOM ? location.origin : undefined },
        events: {
          onReady: () => {
            clearTimeout(timer);
            ready = true;
            try {
              const f = player.getIframe && player.getIframe();
              if (f) {
                f.setAttribute("aria-hidden", "true");
                f.setAttribute("tabindex", "-1");
                f.setAttribute("title", "Music player (hidden)");
                f.setAttribute("allow", "autoplay; encrypted-media");
              }
            } catch {}
            resolve(player);
          },
          onStateChange: (e) => onPlayerState(e.data),
          onError: (e) => { if (FAIL_CODES.has(e.data)) fail(`player error ${e.data}`); },
          onAutoplayBlocked: () => fail("autoplay blocked"),
        },
      });
    }));
  }

  function onPlayerState(s) {
    lastPlayerState = s;
    if (!want) return;                         // our own stop/seek churn
    if (state === "blocked" || state === "skipping") return; // until the next play()
    if (s === 1) {                             // PLAYING
      clearTimeout(startTimer);
      pendingSnap = true;
      setState("playing");
    } else if (s === 3) {                      // BUFFERING
      if (state === "playing") freezeAt(currentMedia());
      setState("loading");
    } else if (s === 2) {                      // PAUSED (externally, e.g. media keys)
      freezeAt(currentMedia());
      setState("paused");
    } else if (s === 0) {                      // ENDED
      want = false;
      samples.length = 0;
      setState("off");
    }
  }

  function currentMedia() {
    try { return player ? player.getCurrentTime() || 0 : 0; } catch { return 0; }
  }
  function freezeAt(media) { frozenMedia = media; samples.length = 0; }

  function fail(why) {
    if (disposed) return;
    clearTimeout(startTimer);
    api.lastError = why;
    setState("blocked");                       // before pausing: ignore the PAUSED echo
    try { player && player.pauseVideo && player.pauseVideo(); } catch {}
    clearTimeout(blockTimer);
    if (want) {
      showToast();
      blockTimer = setTimeout(() => { if (want && state === "blocked") setState("skipping"); }, 600);
    }
  }

  function startPlayback() {
    if (!want || !player) return;
    try {
      player.unMute && player.unMute();
      player.setVolume && player.setVolume(85);
      player.playVideo();
    } catch (e) { return fail(String(e)); }
    clearTimeout(startTimer);
    startTimer = setTimeout(() => {
      if (want && state !== "playing" && lastPlayerState !== 1) fail("playback did not start (autoplay refused?)");
    }, startTimeoutMs);
  }

  // ---- public API
  const api = {
    frozen: false,
    lastError: null,
    get state() { return state; },
    get offset() { return offset; },

    /** Preload the API + player (call on any first user gesture). Never plays. */
    warm() { if (!disposed) ensurePlayer().catch(() => {}); },

    /** Must be called inside the click handler (user gesture). */
    play() {
      if (disposed) return;
      want = true;
      api.lastError = null;
      clearTimeout(blockTimer);
      samples.length = 0;
      modelOff = null;
      pendingSnap = true;
      setState("loading");
      if (!videoId) { fail("no song configured (audio_source.id)"); return; }
      if (ready) { startPlayback(); return; }   // synchronous inside the gesture
      ensurePlayer().then(startPlayback, (e) => fail(String(e && e.message || e)));
    },

    stop() {
      want = false;
      clearTimeout(startTimer);
      clearTimeout(blockTimer);
      try { if (player && ready) { player.pauseVideo(); player.seekTo(0, true); } } catch {}
      samples.length = 0;
      modelOff = null;
      frozenMedia = 0;
      setState("off");
    },

    toggle() { (want ? api.stop : api.play)(); },

    setOffset(s) { offset = Number(s) || 0; },

    /** The beat clock at engine wall time nowSeconds. */
    clock(nowSeconds) {
      const now = nowSeconds ?? (typeof performance !== "undefined" ? performance.now() / 1000 : 0);
      const dt = lastNow == null ? 0 : Math.max(0, now - lastNow);
      lastNow = now;
      let media;
      if (state === "playing" && player) {
        if (now - lastPoll >= 0.25 || pendingSnap || modelOff == null) {
          lastPoll = now;
          const m = currentMedia();
          samples.push({ now, d: m - now });
          while (samples.length > 12 || (samples.length && now - samples[0].now > 0.6)) samples.shift();
        }
        // upper envelope of (media - now) over ~0.6 s: stale reports only ever lag
        let target = -Infinity;
        for (const s of samples) target = Math.max(target, s.d);
        if (modelOff == null || pendingSnap || Math.abs(target - modelOff) > 0.75) {
          // first sample, resume, or a seek: snap (forward jumps are fine; backwards only on seek)
          modelOff = target;
          pendingSnap = false;
          samples.length = 0;
          samples.push({ now, d: target });
        } else {
          // PLL-ish slew: time constant 0.2 s, visual rate stays within [0.75, 1.25], so a
          // 0.1 s error closes in ~0.5 s and the clock never runs backwards
          const err = target - modelOff;
          const step = clamp(err * Math.min(1, dt / 0.2), -0.25 * dt, 0.25 * dt);
          modelOff += step;
        }
        media = now + modelOff;
        frozenMedia = media;
      } else {
        media = frozenMedia;
      }
      let t = media + offset;
      // never visibly backwards while playing (except a deliberate seek/snap > 0.75 s)
      if (state === "playing" && t < lastOut && lastOut - t < 0.75) t = lastOut;
      lastOut = t;
      const playing = state === "playing";
      return clockAt(map, t, { playing, state });
    },

    dispose() {
      disposed = true;
      want = false;
      clearTimeout(startTimer);
      clearTimeout(blockTimer);
      if (hasDOM) {
        window.removeEventListener("pointerdown", warmOnce, true);
        window.removeEventListener("keydown", warmOnce, true);
      }
      try { player && player.destroy && player.destroy(); } catch {}
      host && host.remove();
      toastEl && toastEl.remove();
      player = null;
      setState("off");
    },
  };

  // ---- lazy warm-up on the first gesture anywhere
  function warmOnce() {
    window.removeEventListener("pointerdown", warmOnce, true);
    window.removeEventListener("keydown", warmOnce, true);
    api.warm();
  }
  if (hasDOM && opts.gestureWarmup !== false && !opts.YT) {
    window.addEventListener("pointerdown", warmOnce, true);
    window.addEventListener("keydown", warmOnce, true);
  }

  // ---- toast (the only DOM besides the hidden player)
  let toastEl = null, toastTimer = 0;
  function showToast() {
    if (!hasDOM || opts.toast === false) return;
    const reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (!toastEl) {
      toastEl = document.createElement("div");
      toastEl.setAttribute("role", "status");
      toastEl.setAttribute("aria-live", "polite");
      toastEl.className = "music-toast";
      toastEl.style.cssText = "position:fixed;left:50%;bottom:24px;transform:translateX(-50%);" +
        "max-width:calc(100% - 32px);padding:8px 14px;border-radius:999px;" +
        "background:rgba(28,22,18,.86);color:#f4e9dc;font:14px/1.3 system-ui,sans-serif;" +
        "box-shadow:0 2px 10px rgba(0,0,0,.35);z-index:50;pointer-events:none;opacity:0;" +
        (reduce ? "" : "transition:opacity .35s ease;");
      document.body.appendChild(toastEl);
    }
    toastEl.textContent = "Couldn’t reach the record — the needle skips";
    requestAnimationFrame(() => { if (toastEl) toastEl.style.opacity = "1"; });
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => { if (toastEl) toastEl.style.opacity = "0"; }, 4000);
  }

  return api;
}

// ======================================================================== small utils
function upperBound(arr, x) { // first index with arr[i] > x
  let lo = 0, hi = arr.length;
  while (lo < hi) { const mid = (lo + hi) >> 1; if (arr[mid] <= x) lo = mid + 1; else hi = mid; }
  return lo;
}
function nearestIndex(arr, x) {
  const i = upperBound(arr, x);
  if (i <= 0) return 0;
  if (i >= arr.length) return arr.length - 1;
  return x - arr[i - 1] <= arr[i] - x ? i - 1 : i;
}
function rangeStep(a, b, s) { const r = []; for (let i = a; i < b; i += s) r.push(i); return r; }
function clamp(x, a, b) { return x < a ? a : x > b ? b : x; }
function clamp01(x) { return clamp(x, 0, 1); }
