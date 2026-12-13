// node tools/music_web_test.mjs [--real] [--shots docs/shots/dance/music]
// Browser checks of src/world/music.js through tools/web/dance_music.html (Chromium via Playwright):
// frozen ?song= mode, the fake-player state machine, the blocked fallback (API unreachable,
// unembeddable error), and, with --real, a live YouTube attempt (headless may refuse audio).
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const { chromium } = require("playwright");

const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const args = process.argv.slice(2);
const real = args.includes("--real");
const shotsDir = args.includes("--shots") ? args[args.indexOf("--shots") + 1] : null;
const types = { ".html": "text/html", ".js": "text/javascript", ".mjs": "text/javascript", ".json": "application/json" };
const server = http.createServer((req, res) => {
  const f = path.join(root, decodeURIComponent(new URL(req.url, "http://x").pathname));
  if (!f.startsWith(root) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { "content-type": types[path.extname(f)] || "application/octet-stream" });
  fs.createReadStream(f).pipe(res);
});
await new Promise((r) => server.listen(0, r));
const base = `http://127.0.0.1:${server.address().port}/tools/web/dance_music.html`;
const browser = await chromium.launch({ args: ["--autoplay-policy=no-user-gesture-required"] });
let pass = 0, fail = 0;
const check = (ok, msg) => { ok ? pass++ : fail++; console.log((ok ? "  ok  " : "  FAIL ") + msg); };

async function open(query, { blockYT = false } = {}) {
  const ctx = await browser.newContext({ viewport: { width: 1000, height: 760 }, deviceScaleFactor: 1 });
  const page = await ctx.newPage();
  const errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
  if (blockYT) await page.route(/youtube(-nocookie)?\.com/, (r) => r.abort());
  await page.goto(base + query);
  await page.waitForFunction(() => window.__ready === true, null, { timeout: 20000 });
  return { page, ctx, errors };
}
const clock = (page) => page.evaluate(() => { const c = window.__clock; const { map, ...rest } = c; return rest; });
async function shot(page, name) {
  if (!shotsDir) return;
  fs.mkdirSync(shotsDir, { recursive: true });
  await page.screenshot({ path: path.join(shotsDir, name), type: "jpeg", quality: 85 });
}

console.log("frozen ?song=");
{
  const { page, ctx, errors } = await open("?song=103.2");
  const a = await clock(page); await page.waitForTimeout(300); const b = await clock(page);
  check(a.playing && a.state === "playing" && Math.abs(a.t - 103.2) < 1e-9, `t=${a.t} playing=${a.playing}`);
  check(a.beat === b.beat && a.sectionName === b.sectionName, `frozen: beat ${a.beat.toFixed(3)} section ${a.sectionLabel}`);
  check(!(await page.$("iframe")), "no player iframe in frozen mode");
  check(errors.length === 0, "no page errors " + errors.join("; "));
  await shot(page, "debug_frozen_103s.jpg");
  await ctx.close();
}

console.log("fake player: play -> playing, beat advances, stop -> off");
{
  const { page, ctx } = await open("?fake=play");
  await page.click("#play");
  check(await page.evaluate(() => window.__music.state) === "loading", "loading right after click");
  await page.waitForFunction(() => window.__clock.state === "playing", null, { timeout: 5000 });
  const a = await clock(page); await page.waitForTimeout(1000); const b = await clock(page);
  check(b.playing && b.t - a.t > 0.8 && b.t - a.t < 1.3, `advances ~1 s: ${(b.t - a.t).toFixed(3)}`);
  check(b.beat - a.beat > 1.5 && b.beat - a.beat < 2.6, `~2 beats/s: ${(b.beat - a.beat).toFixed(2)}`);
  await page.evaluate(() => window.__fakePlayer.seekTo(103.2));
  await page.waitForTimeout(400);
  const c = await clock(page);
  check(Math.abs(c.t - 103.6) < 0.25 && c.sectionName === "peak", `seek snaps: t=${c.t.toFixed(2)} ${c.sectionLabel}`);
  await shot(page, "debug_playing_fake.jpg");
  await page.click("#play"); await page.waitForTimeout(100);
  const d = await clock(page);
  check(d.state === "off" && !d.playing, "stop -> off");
  await ctx.close();
}

console.log("tap-along calibration (synthetic taps 30 ms late) and ?offset=");
{
  const { page, ctx } = await open("?fake=play&offset=0.05");
  check((await page.evaluate(() => window.__music.offset)) === 0.05, "?offset= overrides the map");
  await page.click("#play");
  await page.waitForFunction(() => window.__clock.state === "playing", null, { timeout: 5000 });
  // press Space 30 ms after each of the next 16 beats, as a late human would
  await page.evaluate(() => new Promise((done) => {
    let n = 0;
    const loop = () => {
      const c = window.__clock;
      const toNext = (1 - c.beatPhase) * 0.4938 + 0.03;
      setTimeout(() => {
        dispatchEvent(new KeyboardEvent("keydown", { code: "Space", key: " " }));
        if (++n < 16) setTimeout(loop, 150); else done();
      }, toNext * 1000);
    };
    loop();
  }));
  const cal = await page.evaluate(() => window.__calibration);
  const line = await page.$eval("#paste", (e) => e.textContent).catch(() => "");
  check(cal && Math.abs(cal.median_ms - 30) < 15 && Math.abs(cal.suggested - 0.02) < 0.015,
    `median ${cal && cal.median_ms.toFixed(1)} ms -> suggested ${cal && cal.suggested}`);
  check(/^"calibration_offset_s": -?\d+\.\d{3}$/.test(line), "paste line: " + line);
  await shot(page, "debug_tap_calibration.jpg");
  await ctx.close();
}

console.log("blocked: unembeddable (error 150) -> blocked -> skipping, toast");
{
  const { page, ctx } = await open("?fake=error150");
  await page.click("#play");
  await page.waitForFunction(() => window.__clock.state === "blocked", null, { timeout: 5000 });
  check(!(await clock(page)).playing, "blocked: playing=false");
  await page.waitForFunction(() => window.__clock.state === "skipping", null, { timeout: 3000 });
  check(!(await clock(page)).playing, "skipping: playing=false");
  const toast = await page.$eval(".music-toast", (e) => ({ text: e.textContent, role: e.getAttribute("role") })).catch(() => null);
  check(toast && /needle skips/.test(toast.text) && toast.role === "status", "toast: " + (toast && toast.text));
  await shot(page, "debug_blocked.jpg");
  await page.click("#play"); await page.waitForTimeout(100);
  check((await clock(page)).state === "off", "toggle from skipping -> off");
  await ctx.close();
}

console.log("blocked: autoplay refused (never starts)");
{
  const { page, ctx } = await open("?fake=never");
  await page.click("#play");
  await page.waitForFunction(() => window.__clock.state === "blocked", null, { timeout: 8000 });
  check(true, "never-starting player -> blocked within 5 s");
  await ctx.close();
}

console.log("blocked: YouTube unreachable (route aborted, apitimeout 1500)");
{
  const { page, ctx } = await open("?apitimeout=1500", { blockYT: true });
  await page.click("#play");
  const t0 = Date.now();
  await page.waitForFunction(() => ["blocked", "skipping"].includes(window.__clock.state), null, { timeout: 8000 });
  check(Date.now() - t0 < 3000, `blocked after ${Date.now() - t0} ms`);
  check(!(await clock(page)).playing, "playing=false");
  await ctx.close();
}

if (real) {
  console.log("real YouTube (network permitting)");
  const { page, ctx } = await open("");
  await page.mouse.click(5, 5); // first gesture -> warm
  await page.waitForTimeout(2500);
  await page.click("#play");
  try {
    await page.waitForFunction(() => ["playing", "blocked", "skipping"].includes(window.__clock.state), null, { timeout: 15000 });
  } catch {}
  const c = await clock(page);
  const info = await page.evaluate(() => ({ err: window.__music.lastError, log: document.getElementById("log").textContent }));
  console.log("  state:", c.state, "error:", info.err, "\n  log:", info.log.trim().split("\n").join(" | "));
  if (c.state === "playing") {
    const samples = [];
    for (let i = 0; i < 12; i++) {
      samples.push(await page.evaluate(() => ({ wall: performance.now() / 1000, t: window.__clock.t })));
      await page.waitForTimeout(500);
    }
    const rate = (samples.at(-1).t - samples[0].t) / (samples.at(-1).wall - samples[0].wall);
    let mono = true; for (let i = 1; i < samples.length; i++) if (samples[i].t < samples[i - 1].t) mono = false;
    check(Math.abs(rate - 1) < 0.02 && mono, `real playback: rate ${rate.toFixed(4)}, monotonic ${mono}`);
    await shot(page, "debug_playing_youtube.jpg");
  } else check(["blocked", "skipping"].includes(c.state), "real: ended in a defined fallback state");
  await ctx.close();
}

await browser.close(); server.close();
console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
