// node tools/music_test.mjs — unit tests for src/world/music.js (pure clock + player state machine)
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
import assert from "node:assert/strict";
import { prepareMap, clockAt, timeToBeat, beatToTime, nextBeatTime, songParam, musicParams, loadSong, createMusic } from "../src/world/music.js";

const here = dirname(fileURLToPath(import.meta.url));
const real = prepareMap(JSON.parse(readFileSync(join(here, "../content/music/worlds_end_rhapsody.beats.json"), "utf8")));

let passed = 0, failed = 0;
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
async function test(name, fn) {
  try { await fn(); passed++; console.log("  ok  " + name); }
  catch (e) { failed++; console.log("  FAIL " + name + "\n       " + (e.stack || e).toString().split("\n").slice(0, 3).join("\n       ")); }
}
const near = (a, b, eps = 1e-6, msg = "") => assert.ok(Math.abs(a - b) <= eps, `${msg} ${a} != ${b} (±${eps})`);

// A tiny synthetic map: 120 BPM, beats every 0.5 s from 1.0, downbeats every 4 beats from beat 0.
const toy = prepareMap({
  duration: 12,
  beats: Array.from({ length: 16 }, (_, i) => 1 + i * 0.5),
  downbeats: [1, 3, 5, 7],
  downbeat_phase: 0,
  beat_energy: Array.from({ length: 16 }, (_, i) => i / 15),
  section_starts: [0, 3, 7],
  section_names: ["intro", "verse", "peak"],
  sections: [{ label: "intro" }, { label: "verse A" }, { label: "peak" }],
  phrase_beats: [0, 8],
});

console.log("clockAt (synthetic map)");
await test("beat index on a beat and halfway", () => {
  near(clockAt(toy, 1.0).beat, 0);
  near(clockAt(toy, 1.25).beat, 0.5);
  near(clockAt(toy, 3.0).beat, 4);
  near(clockAt(toy, 3.0).beatPhase, 0);
  near(clockAt(toy, 3.4).beatPhase, 0.8);
});
await test("extrapolates before the first and after the last beat", () => {
  near(clockAt(toy, 0.5).beat, -1);
  near(clockAt(toy, 9.0).beat, 16);
  near(clockAt(toy, 0.5).beatPhase, 0);
});
await test("bar counts from downbeats", () => {
  near(clockAt(toy, 1.0).bar, 0);
  near(clockAt(toy, 2.0).bar, 0.5);
  near(clockAt(toy, 5.0).bar, 2);
  near(clockAt(toy, 8.0).bar, 3.5);
  assert.equal(clockAt(toy, 2.5).beatInBar, 3);
});
await test("downbeat window is ±40 ms", () => {
  assert.equal(clockAt(toy, 3.0).downbeat, true);
  assert.equal(clockAt(toy, 3.039).downbeat, true);
  assert.equal(clockAt(toy, 2.961).downbeat, true);
  assert.equal(clockAt(toy, 3.05).downbeat, false);
  assert.equal(clockAt(toy, 2.0).downbeat, false); // a beat but not a downbeat
});
await test("energy interpolates and clamps", () => {
  near(clockAt(toy, 1.25).energy, 0.5 / 15);
  near(clockAt(toy, 0).energy, 0);
  near(clockAt(toy, 100).energy, 1);
});
await test("sections, names, labels", () => {
  const c = clockAt(toy, 4);
  assert.equal(c.section, 1); assert.equal(c.sectionName, "verse"); assert.equal(c.sectionLabel, "verse A");
  assert.equal(clockAt(toy, 2.99).section, 0);
  assert.equal(clockAt(toy, 7).sectionName, "peak");
  near(clockAt(toy, 5).sectionPhase, 0.5);
});
await test("phrases", () => {
  assert.equal(clockAt(toy, 0.9).phrase, -1);
  assert.equal(clockAt(toy, 1).phrase, 0);
  assert.equal(clockAt(toy, 5).phrase, 1);
});
await test("playing/state options and contract keys", () => {
  const c = clockAt(toy, 2, { playing: false });
  assert.equal(c.playing, false); assert.equal(c.state, "off");
  for (const k of ["playing", "t", "beat", "beatPhase", "bar", "downbeat", "energy", "section", "sectionName", "state", "map"])
    assert.ok(k in c, "missing " + k);
  assert.equal(c.map, toy);
});
await test("timeToBeat / beatToTime are inverse", () => {
  for (const t of [0.2, 1, 1.3, 4.77, 8.5, 11]) near(beatToTime(toy, timeToBeat(toy, t)), t, 1e-9);
});
await test("nextBeatTime", () => {
  near(nextBeatTime(toy, 1.0), 1.5);
  near(nextBeatTime(toy, 1.1, { downbeat: true }), 3);
  assert.equal(nextBeatTime(toy, 99), Infinity);
});
await test("songParam", () => {
  assert.equal(songParam("?song=103.5&t=2"), 103.5);
  assert.equal(songParam("?t=2"), null);
  assert.equal(songParam("?song=abc"), null);
});

console.log("clockAt (real map)");
await test("map shape (backward compatible keys + additions)", () => {
  for (const k of ["beats", "downbeats", "downbeat_phase", "beat_energy", "section_starts", "bpm", "audio_source"]) assert.ok(k in real, k);
  assert.equal(real.beats.length, 680); assert.equal(real.beat_energy.length, 680);
  assert.equal(real.section_starts.length, 11); assert.equal(real.section_names.length, 11);
  assert.equal(real.energy_curve.length, 680);
  assert.equal(real.audio_source.id, "0XJFSTYryv4");
  for (let i = 1; i < real.beats.length; i++) assert.ok(real.beats[i] > real.beats[i - 1]);
});
await test("known times: first beat, downbeats, a section start", () => {
  const b = real.beats;
  near(clockAt(real, b[0]).beat, 0, 1e-9);
  near(clockAt(real, b[100]).beat, 100, 1e-9);
  near(clockAt(real, (b[100] + b[101]) / 2).beatPhase, 0.5, 1e-9);
  const d5 = real.downbeats[5];
  const c = clockAt(real, d5);
  assert.equal(c.downbeat, true); near(c.bar, 5, 1e-9); assert.equal(c.beatInBar, 0);
  const s = real.section_starts[4];
  assert.equal(clockAt(real, s + 0.01).section, 4);
  assert.equal(clockAt(real, s + 0.01).sectionName, real.section_names[4]);
});
await test("every downbeat is a beat; bar 1 of each section is a downbeat", () => {
  const set = new Set(real.beats.map((x) => x.toFixed(3)));
  for (const d of real.downbeats) assert.ok(set.has(d.toFixed(3)), d);
  for (const s of real.sections) if (s.bar1_beat != null) assert.equal((s.bar1_beat - real.downbeat_phase) % 4, 0);
});
await test("energy is 0..1 and varies by section", () => {
  let lo = 1, hi = 0;
  for (let t = 0; t < 341; t += 0.37) { const e = clockAt(real, t).energy; assert.ok(e >= 0 && e <= 1); lo = Math.min(lo, e); hi = Math.max(hi, e); }
  assert.ok(hi - lo > 0.4, `energy range ${lo}..${hi}`);
});
await test("accents and phrases reference real beats", () => {
  for (const a of real.accents) near(real.beats[a.beat], a.t, 1e-6);
  for (let i = 0; i < real.phrases.length; i++) near(real.beats[real.phrase_beats[i]], real.phrases[i], 1e-6);
});
await test("beat is monotonic across the song", () => {
  let prev = -Infinity;
  for (let t = 0; t < 342; t += 0.01) { const b = clockAt(real, t).beat; assert.ok(b >= prev - 1e-9); prev = b; }
});

console.log("song selection (data) and URL params");
await test("musicParams: ?song= ?offset= ?track=", () => {
  assert.deepEqual(musicParams("?song=12.5&offset=-0.03&track=foo"), { song: 12.5, offset: -0.03, track: "foo" });
  assert.deepEqual(musicParams(""), { song: null, offset: null, track: null });
  assert.equal(musicParams("?offset=x").offset, null);
});
{
  const files = {
    "http://localhost/content/music/playlist.json": { version: 1, default: "a", songs: { a: { beats: "content/music/a.json" }, b: { beats: "/content/music/b.json" } } },
    "http://localhost/content/music/a.json": { beats: [1, 2], section_starts: [0], audio_source: { id: "AAA" } },
    "http://localhost/content/music/b.json": { beats: [1, 2, 3], section_starts: [0], audio_source: { id: "BBB" } },
  };
  const realFetch = globalThis.fetch, warn = console.warn; const warnings = [];
  globalThis.fetch = async (u) => files[u] ? { ok: true, json: async () => structuredClone(files[u]) } : { ok: false, status: 404 };
  console.warn = (m) => warnings.push(m);
  await test("loadSong picks default, ?track=, unknown track -> default + warn", async () => {
    const pl = "http://localhost/content/music/playlist.json";
    assert.equal((await loadSong({ playlist: pl })).audio_source.id, "AAA");
    const b = await loadSong({ playlist: pl, id: "b" });
    assert.equal(b.audio_source.id, "BBB"); assert.equal(b.songId, "b");
    assert.equal((await loadSong({ playlist: pl, id: "zzz" })).audio_source.id, "AAA");
    assert.ok(warnings.some((w) => /zzz/.test(w)));
  });
  await test("loadSong: missing playlist -> fallback beats, else null (never throws)", async () => {
    const m = await loadSong({ playlist: "http://localhost/nope.json", fallback: "http://localhost/content/music/b.json" });
    assert.equal(m.audio_source.id, "BBB");
    assert.equal(await loadSong({ playlist: "http://localhost/nope.json" }), null);
  });
  globalThis.fetch = realFetch; console.warn = warn;
}
await test("createMusic with no map is a safe stand-in (skips, never plays)", async () => {
  const warn = console.warn; console.warn = () => {};
  const m = createMusic({ map: null, toast: false, YT: { Player: class {} } });
  console.warn = warn;
  assert.equal(m.clock(1).playing, false);
  m.play(); await wait(10);
  assert.equal(m.state, "blocked"); assert.match(m.lastError, /no song/);
  m.dispose();
});

// ------------------------------------------------------------------ player state machine
console.log("createMusic (fake YouTube API)");
function fakeYT({ errorCode = null, neverPlays = false, startDelay = 20 } = {}) {
  const log = [];
  class Player {
    constructor(_el, cfg) {
      this.cfg = cfg; this.t = 0; this.state = -1; this.wall = null; log.push("new"); fake.player = this;
      setTimeout(() => cfg.events.onReady({ target: this }), 5);
    }
    _now() { return fake.now; }
    playVideo() {
      log.push("play");
      if (errorCode != null) return setTimeout(() => this.cfg.events.onError({ data: errorCode }), 5);
      if (neverPlays) { this.state = -1; return; }
      setTimeout(() => { this._set(3); setTimeout(() => { this.wall = this._now() - this.t; this._set(1); }, startDelay); }, 1);
    }
    pauseVideo() { log.push("pause"); this.t = this.getCurrentTime(); this.wall = null; this._set(2); }
    seekTo(s) { this.t = s; if (this.wall != null) this.wall = this._now() - s; }
    getCurrentTime() { return this.wall != null && this.state === 1 ? this._now() - this.wall : this.t; }
    unMute() {} setVolume() {} destroy() { log.push("destroy"); } getIframe() { return null; }
    _set(s) { this.state = s; this.cfg.events.onStateChange({ data: s, target: this }); }
  }
  const fake = { Player, log, now: 0 };
  return fake;
}

await test("frozen ?song= mode returns clockAt(map, song), no player", () => {
  const m = createMusic({ map: real, song: 103.05 });
  const c = m.clock(5);
  assert.equal(c.playing, true); assert.equal(c.state, "playing"); near(c.t, 103.05);
  assert.deepEqual(m.clock(99).beat, c.beat);
});
await test("off -> loading -> playing -> off; clock follows getCurrentTime + offset", async () => {
  const YT = fakeYT(); const states = [];
  const m = createMusic({ map: real, YT, offset: 0.1, onState: (s) => states.push(s) });
  assert.equal(m.clock(0).playing, false);
  m.play();
  assert.equal(m.state, "loading");
  await wait(60);
  assert.equal(m.state, "playing");
  YT.now = 10; let c = m.clock(10);
  assert.equal(c.playing, true);
  near(c.t, YT.player.getCurrentTime() + 0.1, 1e-6, "t = media + offset");
  // advance the fake media clock and the engine clock together: t tracks media + offset
  const base = c.t;
  for (let i = 1; i <= 20; i++) { YT.now = 10 + i * 0.05; c = m.clock(10 + i * 0.05); }
  near(c.t - base, 1.0, 1e-6, "advanced 1 s");
  m.toggle();
  assert.equal(m.state, "off"); assert.equal(m.clock(12).playing, false);
  assert.deepEqual(states.slice(0, 3), ["loading", "playing", "off"]);
});
await test("a 120 ms lag is slewed (never backwards), noticed within 0.6 s, closed ~0.6 s later", async () => {
  const YT = fakeYT(); const m = createMusic({ map: real, YT });
  m.play(); await wait(60);
  let now = 100; YT.now = now; m.clock(now);
  // media suddenly runs 0.12 s behind the wall model (audio clock drift / stall)
  const p = []; let prev = m.clock(now).t;
  const inst = { lag: 0.12 };
  let lagStart = now;
  for (let i = 0; i < 120; i++) {
    now += 1 / 60;
    YT.now = now - (now > lagStart ? inst.lag : 0);
    const c = m.clock(now);
    assert.ok(c.t >= prev - 1e-9, "never backwards"); prev = c.t;
    p.push(c.t - YT.now);
  }
  near(p[p.length - 1], 0, 0.01, "converged");
  const idx = p.findIndex((e) => Math.abs(e) < 0.02);
  // detection needs the 0.6 s envelope window to forget the old reports, then ~0.5 s of slew
  assert.ok(idx >= 0 && idx < 81, "within 1.35 s, idx=" + idx);
});
await test("a seek (> 0.75 s) snaps", async () => {
  const YT = fakeYT(); const m = createMusic({ map: real, YT });
  m.play(); await wait(60);
  YT.now = 50; m.clock(50);
  YT.now = 50 + 30; // jumped 30 s ahead in media terms only
  const c = m.clock(50.3); // next poll
  near(c.t, 80, 0.01);
});
await test("buffering freezes the clock, playing=false, state loading; resumes without a jump", async () => {
  const YT = fakeYT(); const m = createMusic({ map: real, YT });
  m.play(); await wait(60);
  YT.now = 20; m.clock(20); YT.now = 20.5; const c0 = m.clock(20.5);
  assert.equal(c0.playing, true);
  const pl = YT.player;
  pl.t = pl.getCurrentTime(); pl.wall = null; pl._set(3);          // stall at media = c0.t
  YT.now = 22; const c1 = m.clock(22);
  assert.equal(c1.state, "loading"); assert.equal(c1.playing, false); near(c1.t, c0.t, 0.02);
  pl.wall = YT.now - pl.t; pl._set(1);                               // resumes where it stalled
  const c2 = m.clock(22.01);
  assert.equal(c2.playing, true); near(c2.t, c0.t, 0.03);
});
await test("external pause -> paused (playing=false)", async () => {
  const YT = fakeYT(); const m = createMusic({ map: real, YT });
  m.play(); await wait(60);
  YT.now = 5; m.clock(5);
  YT.player.pauseVideo();
  assert.equal(m.state, "paused"); assert.equal(m.clock(6).playing, false);
});
for (const code of [2, 5, 100, 101, 150]) {
  await test(`onError ${code} -> blocked -> skipping; playing stays false`, async () => {
    const YT = fakeYT({ errorCode: code }); const states = [];
    const m = createMusic({ map: real, YT, onState: (s) => states.push(s), toast: false });
    m.play(); await wait(30);
    assert.equal(m.state, "blocked"); assert.equal(m.clock(1).playing, false);
    await wait(700);
    assert.equal(m.state, "skipping"); assert.equal(m.clock(2).playing, false);
    m.toggle(); assert.equal(m.state, "off");
    assert.deepEqual(states, ["loading", "blocked", "skipping", "off"], JSON.stringify(states));
  });
}
await test("autoplay refused (never starts) -> blocked after startTimeout", async () => {
  const YT = fakeYT({ neverPlays: true });
  const m = createMusic({ map: real, YT, startTimeoutMs: 80, toast: false });
  m.play(); await wait(150);
  assert.equal(m.state, "blocked"); assert.equal(m.clock(1).playing, false);
  m.dispose();
});
await test("API never loads (no DOM, no YT) -> blocked", async () => {
  const m = createMusic({ map: real, apiTimeoutMs: 50, toast: false });
  m.play(); await wait(30);
  assert.equal(m.state, "blocked");
  m.dispose();
});

console.log(`\n${passed} passed, ${failed} failed`);
process.exit(failed ? 1 : 0);
