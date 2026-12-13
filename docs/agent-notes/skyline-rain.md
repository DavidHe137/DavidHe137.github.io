# Skyline rain-on-glass unit: learnings (Problem → Workaround → Where it applies)

Module: `src/world/rain.js` (see its header for the interface). Preview: `tools/web/skyline_rain.html`.

## Architecture that worked
- **Refract a screen-space copy of the frame, not the scene.** The engine copies far scene + interior opaques into a
  mipmapped HalfFloat RT before the glass pass (`ctx.backgroundTexture`). Each drop samples it at
  `uv - dir * (n-1)·tilt · pixelsPerRadian`: a convex lens sees the opposite side, so the image flips for free.
  The mip level is `log2(field / dropRadiusPx)`: small drops average a wide field, big ones show a sharp mini city.
  → Any lens-on-glass effect in a forward renderer.
- **The screen-space Jacobian replaces matrices.** `inverse(mat2(dFdx(p), dFdy(p)))` maps glass metres to pixels, so
  offsets, AA width (`gPx`) and LOD need no view/projection uniforms. → Any decal-space effect that must talk in pixels.
- **onBeforeCompile can replace the WHOLE shader** of a built-in material (MeshPhysical `GLASS_window`): the prefix still
  declares modelMatrix/viewMatrix/cameraPosition/position. Keep `<logdepthbuf_*>`, `<tonemapping_fragment>`,
  `<colorspace_fragment>`. Set `transmission = 0` or three runs its own transmission pass. Add `customProgramCacheKey`.
- **Per-mesh uniforms on a shared material don't refresh between draws** (three only re-uploads when the material
  changes). → Clone the material per mesh in `install()`, or set `material.uniformsNeedUpdate = true` in `onBeforeRender`.

## DOF interplay (the big gotcha)
- **Problem:** the engine's DOF is depth-based and runs after the glass. If the glass writes no depth, the drops get the
  CoC of the city at infinity and vanish. If it writes depth everywhere, the city is treated as 1.5 m away and is sharp.
  → **`gl_FragDepth` = the glass depth only under drops (m > 0.5 and radius > 1.6 px) and the rivulet film, far plane
  elsewhere** (LessEqual passes at the cleared far plane; uses `uFarDepth` = 0 for reverse-Z).
- **Problem:** pixels at the glass depth are not defocused, so the sharp background seen around and through them
  showed up as sharp halos and ladders (a "sharp skyscraper" inside a rivulet). → Wherever we write glass depth,
  sample the background pre-blurred at `uGlassBackLod ≈ log2(0.6 · CoC_inf px)`.
- **Problem:** sub-pixel droplets writing glass depth became a halftone of sharp dots inside big bokeh discs.
  → Fade drops below ~1–1.8 px into an area-weighted haze term and never give them glass depth.
- **Preview DOF artifacts:** a 200-tap Vogel gather at a 145 px radius on 1/3-res made dotted bokeh. → Mipmap the
  small RT and read it at `textureLod(log2(spacing))`. Macro shots at f/2, 15 cm: tilt the camera even 7° and the DOF
  slab is millimetres thin, which is physically right but reads as a bug. → Keep macro cameras perpendicular.

## Preview pipeline gotcha
- **Rendering skyline and interior in one depth buffer made the glass fail its depth test** against distant geometry,
  because non-drop pixels write the far plane. → Mirror the engine: render the far scene, `clearDepth()`, then the interior,
  then the glass. → Anything that writes gl_FragDepth = far.

## Tuned values (with reasons)
- Drop layers: big 26 mm cells (r 2.6–6.2 mm, ~35 % alive, merged lobes, sag 0.74/1.22); mid 10.5 mm (0.8–3.6 mm);
  small 5.8 mm (0.35–1.6 mm); mist 2.7 mm / 1.1 mm only when resolvable. A 2×2 cell search with full jitter
  removed the grid look that single-cell, constrained jitter had. Cluster noise at about 2.6 cycles/m with a zero floor
  gives dry patches. Smaller drops skip any cell inside a big drop's 1.9 R (big drops swallow neighbours).
- Lens: deviation `0.34 · asin(0.94·|q|) · 1.6 · uLens` (contact angle ~70°, both faces), `uLens` 0.8. LOD bias −0.2 for
  tiny drops, −1.9 for big ones (critics called −2.6 "too sharp and saturated").
- The upper half of a drop looks DOWN past the sill. The frame copy only shows the dark interior there, which made every
  drop read as a dark bead. → Fill it with `uBelow` street glow plus a few hashed "inverted street lamp" specks.
- Lamp glints: physical energy (`lamp · 0.04 Fresnel`) is about 0.5 HDR. The first version at ~10 HDR made every small
  drop a bloom blob ("starbursts" after DOF). Small drops get a glint only 45 % of the time, at random positions.
- Rivulets: columns of 34 and 52 mm, 24 % active at rain = 1. Stop-go `u − sin(2πnu)/(2πn)` with n = 2–5 stalls. The path
  is fixed per column (water follows wet channels). The film is a cylindrical lens: blurred inner strip ×1.18, dark
  menisci only when they are ≥ 3 px, and a lamp glint broken by noise ("neon tube" otherwise). Old film breaks up with age.
- Condensation is inside the glass: bottom 3.5–9 cm, corners ~0.11–0.18 m, plus a thin side band. Up close it resolves
  into micro-droplets. It is cleared where a runner went and under drops.

## Critic prompts that gave useful feedback
- Two personas, ONLY the JPEGs plus a brief: (A) "harsh film cinematographer / VFX supervisor", (B) "photographer who has
  shot many rain-on-window photos at night". Each gives per-image 1–10 scores on "would pass as a film still of rain on a
  window" plus 5 ranked fixes, under 400 words. Persistent asks: size spread and clustering, wide rivulets with fat
  heads, drops clear rather than chrome, visible condensation, warm glints.
- Score history: r1 3–3.5, r2 4–5, r3 4–5, r4 4.5, r5 4.5–5 (macro is consistently the best at 6).

## Perf (SwiftShader only; not meaningful for real GPUs)
- One full-screen-ish glass pass: 2 rivulet layers, 1 big + 2 bead layers (each a 2×2 cell search; each bead calls
  `clearAt()` = 2 rivulet evaluations), plus 2 mist layers when close. `quality=low` uses a single cell and 10 bokeh taps.
  Measure on real tiers with `tools/perf.mjs`.

## Round 7
- **Problem:** night drops read as "grey beads". Every critic asked for tiny sharp copies of the city lights inside each drop,
  but the mip-averaged lens smears point lights into the drop's mean colour. Point taps at a low LOD almost never hit a 2 px
  light. → **Gather and re-concentrate:** N taps per drop (10 high, 6 medium, 3 low) in the inverted field, at LOD +3.5,
  where a light's energy is spread over a 16 px block. The excess over the drop's field average (LOD 6.5) is drawn as a
  pinpoint at the tap's q position, ×40 clamped to 3 HDR. Taps are evaluated from the drop CENTRE's screen position
  (`uvC = uv − J·(p − c)`), so every pixel of a drop agrees. → Any small lens or bokeh where point sources must stay points.
- The vertical density gradient (more and bigger drops low on the pane) read as a hard "mask band" once it coincided with
  the horizon. → Softened to ±15 % / ±10 %.

## Round 8 (composed in the lead's skyline_preview)
- **"Heart" drops:** the sag used `d.y > 0 ? above : below`, a hard switch, and a flatter top (0.8) plus a 2θ wobble made a
  notch with two highlights. → `mix(below, above, smoothstep(-0.4r, 0.4r, d.y))`, with the top rounder (0.9–0.94) and less
  wobble.
- **The pendant reflection read as a moon:** a 0.07 rad disc at 0.035 × lamp. → Mirrored shade opening of ~0.032 rad,
  stretched vertically ×1/0.55 (glass ripple), bright below and shade above, ×0.012, and faded to 25 % over bright
  backgrounds (a reflection only shows against dark).
- The lead's preview drives install() with a per-frame mipmapped copy and `glassBackLod = log2(0.6·CoC_inf)`. The
  composed window view is the reference from now on (`skyline_preview.html?cam=window&dof=auto`).

## Round 10
- **The lead's skyline_preview showed drops as sharp as the city** although they write glass depth. Its DofPass returns early
  when `cocInf < 1`, which is the case for a camera focused at infinity, so near-field defocus never runs, and its gather
  radius is capped at cocInf. → `dropCoc` (px): an in-shader defocus for such pipelines. The edge AA widens by
  coc/2 px, contrast spreads as r²/(r + 0.3·coc)², refraction LOD rises, and glints and pinpoints dim.
  → `setBackground(tex, { dropCoc })`.
- **The lamp reflection "moon"** survived every dimming pass in critics' eyes. → Off by default (`lampRefl: 0`); the
  environment provides the real interior reflection.
- **Square highlight pixels at the default camera** came from pinpoints and glints on 2–5 px drops. → Fade both in over
  3–8 px.
- **Vertical water-film smears** (two-octave vnoise, 35 %) soften the view in streaks; critics asked for "a faint film".

## Round 11
- **Orange dot grid at the wide camera:** 2–4 px drops sample a wide, inverted field. The frame copy below the window
  holds the warmly lit interior wall, so every tiny drop turned orange. → Scale the deviation by
  `mix(0.15, 1, smoothstep(2.5, 8, rPix))`, and fade the street fill, sky crescent, rim tint and spec on tiny drops.
- In cityfocus (`dropCoc` > 2) rivulet film no longer takes the glass depth, and its edges and glint spread out, so drops and
  trails defocus together.

## Final (wrap-up per lead)
- **quality tiers:**
  - `high`: every layer, 10 pinpoint taps, mist.
  - `medium`: 6 pinpoint taps, no fine mist.
  - `low`: one cell per bead layer, no small-bead layer, no pinpoint gather, no per-drop `clearAt()` lane test (drops
    clear only where the pixel itself is in a lane), 10 bokeh taps. Visually close at a calm density; much cheaper.
- **Last critic scores** (r11): 4–6, overall about 5, judged against a photoreal rubric. The orchestrator re-scoped the target
  to "cozy, believable, nothing distracting" (≥7), given the faceted low-poly rats.
- **Open asks** worth a next pass if rain comes back into focus:
  - warm interior reflection on the glass (environment and engine own it);
  - stronger clustering with bare patches;
  - rivulets as a flat film with one bright edge, not a tube;
  - star-shaped defocused speckles from the preview DOF at small CoC.
