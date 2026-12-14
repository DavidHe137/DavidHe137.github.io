# Assets track, backdrop unit: the skyline as layered images (SPEC §25b)

Replaces the 5.7 MB / 380k-tri `assets/models/skyline.glb` (rendered live by `src/world/skyline*.js`) with ~0.31 MB of
equirectangular WebP layers baked from that same skyline with its real shaders. Nothing in `src/` or the glb was changed.

## Files
| Path | What |
|---|---|
| `tools/skyline/backdrop_bake.mjs` | the generator (params at the top). `node tools/skyline/backdrop_bake.mjs` (~3 min SwiftShader), `--quick`, `--reuse`, `--png` |
| `tools/web/backdrop_bake.html` | in-browser half of the bake: loads `createSkyline` (tier high, rain-night), band-split shader patch, strip renders, resample, encode |
| `tools/skyline/backdrop_ref.js` | reference runtime, self-contained: `createBackdrop({ json, THREE, loader?, baseUrl })` → `{ object, update(t), setExposure, uniforms, ready, dispose }` (API in its header) |
| `tools/web/backdrop_shim.js` | drop-in for `/src/world/skyline.js` (`createSkyline`/`install`) that returns the backdrop; used by the "after" shots via Playwright `page.route` |
| `tools/web/backdrop_compare.html` | far scene only (before = 3D skyline, after = backdrop) through a flat window-wall stand-in, `?mode=&cam=&t=&skyScale=0.5&pos=&hide=` |
| `tools/skyline/backdrop_shots.mjs` | `page` = real `/kitchen.html` before/after; `compare` = the far-only harness. Writes `docs/shots/assets/backdrop_*` |
| `assets/backdrop/` | `backdrop.json`, `sky/far/water/mid/near/veil.webp`, `masks.webp` |

## Sizes (bake of this commit)
| File | Size (px) | Bytes |
|---|---|---|
| sky.webp | 556×444 (4 px/deg) | 1.3 KB |
| far.webp (sky + city ≥ 950 m, opaque) | 1946×1008 (14 px/deg) | 16.7 KB |
| water.webp | 1946×1008 | 17.6 KB |
| mid.webp (300–950 m) | 1946×1008 | 80.3 KB |
| near.webp (< 300 m) | 1946×1008 | 140.2 KB |
| veil.webp (additive rain) | 487×252 | 0.8 KB |
| masks.webp (lossless) | 973×504 | 54.7 KB |
| **total** | | **311.7 KB** (+ 6.6 KB json) vs 5.66 MB glb |

Runtime: 6 draw calls, 7 textures, ~5k triangles, one tiny shader; no per-frame passes (the 3D skyline was 22 calls incl. a mirror pass).

## Contract (for the engine; `docs/contracts/assets.md` is the lead's)
- **backdrop.json top level:** `radiance_scale` (2.0), `encoding`, `projection`, `draw_order`, `layers[]`, `masks`, `bytes`, `total_bytes`, `params`.
- **Encoding:** STRAIGHT (non-premultiplied) alpha; `linear = srgbToLinear(texel.rgb) * radiance_scale`, in the 3D skyline's linear HDR units
  (`uExposure` 1), no pre-exposure, no tonemap: the engine applies exposure + AgX. Load as `NoColorSpace` and decode in the shader (the ref does),
  or `SRGBColorSpace` and multiply. Radiance above 2.0 clips (lamp cores only). Masks: linear 0..1, lossless, `NoColorSpace`.
- **Projection (the "window mapping"):** equirectangular from `projection.origin_m` = the `default` bookmark position `[-0.33, 1.53, 0.86]`.
  Frame az ∈ [−83°, 56°], el ∈ [−32°, 79°] (az 0 = world −Z, + toward +X; el + up), i.e. 139°×111°. That covers the window opening
  x∈[−1.9,0.15], y∈[1.0,2.85] at z −0.87 seen from every bookmark in front of the glass (engine.json) plus 15° orbit margin.
  `az = atan2(d.x, −d.z)`, `el = asin(d.y)`; frame uv = linear in (az, el); `layer uv = (frameUv − uvRect.xy) / (uvRect.zw − uvRect.xy)`;
  v = 0 at el min (textures are flipY, image row 0 = top). GLSL helper `backdropUV()` is in the json. Content layers are 14 px/deg.
- **Per layer:** `{ name, file, size, uvRect, depth_m, surface, blend, masks, animated, ... }`
  - `surface`: `sphere radius_m` around origin_m (sky 8500, far 1314, mid 612, near 141 = alpha-weighted median of 1/distance) or
    `plane_y` (water: y −16.14, `depth_m` 506 = ray distance 2° below the horizon). Draw each layer on that surface → correct parallax for
    any camera in the room.
  - `blend`: `opaque` (sky, far), `over` (water, mid, near; straight alpha), `additive` (veil).
  - `masks`: `{ file: "masks.webp", channel, meaning }`; `animated`: `"lights"` (far/mid/near, emissive mask), `"water"` (shimmer mask), `"rain"` (veil), `null` (sky).
  - Draw back to front in `draw_order`, depthTest/depthWrite off, in the far scene before `clearDepth()` (as the ref does).
- **rain.js / backgroundTexture:** nothing changes if the engine puts `bd.object` in `skyScene`: the post pass still copies far scene +
  interior into `post.bgRT` and rain.js samples that. For §25c "sample the backdrop directly": composite the layers once (they are static
  except twinkle/shimmer) into one equirect target with the ref shader, and in rain.js look up `backdropUV(viewRay)`; parallax from the room
  is < 1 px for far/water and ≲ 10 px for the near layer at the extreme bookmarks, invisible behind the drop blur.

## Problem → Workaround → Where it applies
- **Splitting one glb into depth layers without touching it.** → *String-patch every banded skyline ShaderMaterial in the harness: a varying
  world position (reuse `vW` where the shader has it), `discard` outside a true-distance band from the origin, and `discard y < WATER_Y`
  (the real render hides anything under the river behind the water). A `uBkMode` uniform swaps the output for the distance, giving the
  layer's median depth.* → Any "bake a three.js scene into layers" tool.
- **Alpha of an HDR layer with additive lights and alpha-blended lines.** → *Render twice with clear 0 and clear 1: premultiplied C = black
  render, α = 1 − mean(white − black). Exact for opaque, alpha-blended and additive content.* → Any layer extraction.
- **Additive glow (lamp halos over empty sky) has α≈0 and cannot live in straight alpha.** → *Convert to coverage: α' = max(α, max(C)/S),
  quantise α' to 8 bits first, then store C/α'. Drawing "over" with the smallest α that keeps the colour in range looks the same.*
  (Earlier premultiplied attempt: libwebp lossy RGB rings into α=0 texels, which then ADD light → light 8×8 boxes around every building.
  Straight alpha makes that ringing harmless.) → Any WebP/AVIF with alpha.
- **The live render veils the farthest towers (One WTC) with the sky dome;** a sky-less far layer showed them crisp and dark. → *Bake the far
  band together with the sky (opaque layer); use the sky-less coverage only to cut the water.* → Skyline bakes.
- **Rain streaks freeze into scratches.** → *Average the rain field over 16 time steps, blur (r 4 px), store as a tiny additive layer, and
  re-break it into falling streaks in the shader (`rainStreak()`).* → Any particle effect baked to a still.
- **three r187 applies a render target's scissor inside `setRenderTarget`.** Setting `rt.scissor`/`scissorTest` after it does nothing for that
  render (and leaks into the next). Also `renderer.autoClear` clears the scissored region on every accumulate. → *Set scissor first, then
  `setRenderTarget`; `autoClear = false` while accumulating.* → Strip/tile renderers.
- **Narrow perspective strips + resample to equirect.** 18° strips, pitched to the frame centre, ±(4–6)° margin; 4 sub-pixel jitters
  (`setViewOffset` with full = view size keeps skyline's `uViewport`/`uPxScale` right) accumulated in a HalfFloat target, copied to Float
  for `readRenderTargetPixels`. Strip density = output density so point and line pixel sizes match the live render.
- **The water's mirror pass sizes itself from the drawing buffer** → set `renderer.setSize(stripW, stripH)` and call `sky.update(t)` before
  each water render to re-arm it.
- **`<img>` uploads are decoded premultiplied** → the ref loads with `ImageBitmapLoader({ premultiplyAlpha: "none", imageOrientation: "flipY" })`.
- **Real-page "after" without editing src/:** Playwright `page.route("**/src/world/skyline.js")` → `tools/web/backdrop_shim.js`.

## Tuned values (top of backdrop_bake.mjs)
- origin = `default` bookmark; bands 300 / 950 m; content 14 px/deg (the live far pass on high renders at skyScale 0.5 ≈ 11–14 px/deg);
  sky 4 px/deg; `radianceScale` 2.0; WebP q82 (sky q70, veil q75), alpha lossless; masks lossless at half res.
- Emissive mask: luminance minus 1.6 × its 7×7 box mean, knee 0.15, floor 0.06. Water shimmer: 0.2 base + 1.5 × (L / 21×21 mean − 1).
- Runtime: `uTwinkle` 0.04 of emissive 2×2 cells (70 % slow on/off with 14–54 s periods, 30 % TV flicker), `uShimmer` 1 (≤ 1.5 texel row
  wobble + 25 % flicker), `uRain` 1 (veil broken into streaks 14–36 px long, 260–420 px/s, 0.2 slant).

## Shots (1600×1000 @1x, t = 30, tier high, SwiftShader)
- `docs/shots/assets/backdrop_{default,window,glass}_{before,after}.jpg`: the REAL `/kitchen.html`; "after" = the same page with
  `/src/world/skyline.js` routed to `tools/web/backdrop_shim.js` (verified: the far scene holds `backdrop_sky…backdrop_veil`).
  Through the rainy, fogged, defocused glass the two are nearly indistinguishable (mean abs diff ≈ 1.2/255 in the window region).
- `docs/shots/assets/backdrop_{cam}_far_{before,after}.jpg`: far scene only through a flat wall stand-in (`backdrop_compare.html`,
  skyScale 0.5 like the engine, AgX, exposure 1.45): the honest comparison, used for the one critique round.

## Visible differences left (see docs/shots/assets/backdrop_*)
- Softer than the 3D skyline when the camera is close to the glass at full resolution (14 px/deg vs ~28 at the `window` cam); matches the
  engine's high tier, which already renders the far scene at half resolution.
- Water reflections smeared and slightly brighter (the bake's mirror pass runs at half the strip resolution); rain cones under the DUMBO lamps
  read as soft glows with streaks instead of the original sparkle.
- Frozen at t = 30: traffic, boats, trains, the plane and the beacon/strobe blinking no longer move (twinkle and water shimmer stand in).
- Near-layer parallax is approximate (one radius, 141 m, for 0–300 m content): up to ~10 px at the extreme bookmarks (herb, glass).
