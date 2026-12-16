# Production bundle and boot prefetch (load speed)

Measured on the live site with a simulated 20 Mbps / 70 ms connection (SwiftShader):
before: 142 requests, ready 15.9 s. After: 60 requests, ready ~9 s; every download done by ~1.8 s.

What changed:
- **`dist/kitchen.js`**: `node tools/build.mjs` bundles src/main.js, three.js and three-mesh-bvh into one
  minified module (429 KB gzip, vs ~720 KB across ~70 module requests on two origins). Full-render-only code
  (skyline.js, GTAO, RectArea tables, KTX2/EXR loaders) is stubbed out of it.
- **kitchen.html picks the script**: dist/kitchen.js on the live site; src/main.js (import map, CDN three) on
  localhost, with `?dev=1`, or with `?render=full`. `?bundle=1` forces the bundle locally.
  So every local tool (tests, bake, audit, shoot) keeps running the live sources.
- **Boot prefetch** (inline script in kitchen.html): all lean boot files start downloading at t=0 in parallel;
  `fetch()` is wrapped to hand each response over once. The boot itself is serial (kitchen -> sky -> props ->
  rats -> dance) and used to pay a round trip per file.
- **No HEAD probes in the bundle**: `head()` answers from the git file list baked in at build time.
- The director's boot seek ran its 2.5 s warm-up twice (createDirector, then brigade): once now.

**After changing anything under src/ (or adding/removing served files), run `node tools/build.mjs` before
publishing.** `node tools/build.mjs --check` exits 1 when dist/kitchen.js is stale.
